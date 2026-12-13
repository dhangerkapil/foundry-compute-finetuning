# Lab 3C paired examples

## Wins

Available: 55. Showing at most 5; unavailable examples are not invented.

### b-extract-test-0002

```json
{
  "id": "b-extract-test-0002",
  "split": "test",
  "case_sha256": "4df51d5d087d84880e96382eb44197f1904bafb26ddbe8f267243bb0fef9794a",
  "input": "From: Gus Mockford <gmockford@example.org>\nTo: complaints@example.com\nDate: 05/23/2026\nSubject: Formal complaint\n\nThis is a formal complaint about my store credit card ending in 0729. In short, the 247.23 USD charge from Sample Mart does not match my receipt.\n\nAlso, a late fee was added even though my payment arrived on time. This comes to 247.23 USD in total. My statement total was 4,158.74 USD. I am disputing this billing error in writing within 60 days of the statement. I want the charge reversed. If that is not possible, I expect compensation for the trouble.\n\nRegards,\nGus Mockford",
  "gold_fields": {
    "customer_name": "Gus Mockford",
    "account_last4": "0729",
    "product": "store credit card",
    "date_of_complaint": "2026-05-23",
    "amount_disputed": "247.23",
    "desired_outcome": "reverse_charge",
    "issues": [
      {
        "issue": "billing_error",
        "evidence": "the 247.23 USD charge from Sample Mart does not match my receipt"
      },
      {
        "issue": "fees_charged",
        "evidence": "a late fee was added even though my payment arrived on time"
      }
    ]
  },
  "gold_code": "CFPB-CC-001",
  "gold_flags": [
    "reg_z_billing_error_notice"
  ],
  "before": {
    "extracted": {
      "customer_name": "Gus Mockford",
      "account_last4": "0729",
      "product": "store credit card",
      "date_of_complaint": "2026-05-23",
      "amount_disputed": "247.23",
      "desired_outcome": "reverse_charge",
      "issues": [
        {
          "issue": "billing_error",
          "evidence": "247.23 USD charge from Sample Mart does not match my receipt."
        },
        {
          "issue": "fees_charged",
          "evidence": "late fee was added even though my payment arrived on time."
        }
      ]
    },
    "code": "CFPB-CC-001",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "regulatory-notice-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-CC-001",
        "product": "Credit card",
        "issue": "Problem with a purchase shown on your statement",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {
        "reg_z": {
          "acknowledge_by": "2027-02-07",
          "resolve_by": "UNKNOWN",
          "outer_90_day_cap": "2027-04-08",
          "condition": "Resolve within two actual complete billing cycles and no later than the cap"
        }
      },
      "notice_flags": [
        "reg_z_billing_error_notice"
      ],
      "raw_notice_flags": [
        "reg_z_billing_error_notice"
      ],
      "flags": [
        "BILLING_CYCLES_REQUIRED",
        "CLOCK_UNKNOWN",
        "reg_z_billing_error_notice"
      ],
      "reasons": [],
      "stp": false,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-08.\n\nThe team will review the billing issue you reported.\n\nThe team will confirm the applicable response timetable.",
        "scheduled_dates_for_reviewer": {
          "reg_z.acknowledge_by": "2027-02-07",
          "reg_z.outer_90_day_cap": "2027-04-08"
        },
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "customer_name": "Gus Mockford",
      "account_last4": "0729",
      "product": "store credit card",
      "date_of_complaint": "2026-05-23",
      "amount_disputed": "247.23",
      "desired_outcome": "reverse_charge",
      "issues": [
        {
          "issue": "billing_error",
          "evidence": "the 247.23 USD charge from Sample Mart does not match my receipt"
        },
        {
          "issue": "fees_charged",
          "evidence": "a late fee was added even though my payment arrived on time"
        }
      ]
    },
    "code": "CFPB-CC-001",
    "extract_valid": true,
    "ticket_correct": true,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "regulatory-notice-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-CC-001",
        "product": "Credit card",
        "issue": "Problem with a purchase shown on your statement",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {
        "reg_z": {
          "acknowledge_by": "2027-02-07",
          "resolve_by": "UNKNOWN",
          "outer_90_day_cap": "2027-04-08",
          "condition": "Resolve within two actual complete billing cycles and no later than the cap"
        }
      },
      "notice_flags": [
        "reg_z_billing_error_notice"
      ],
      "raw_notice_flags": [
        "reg_z_billing_error_notice"
      ],
      "flags": [
        "BILLING_CYCLES_REQUIRED",
        "CLOCK_UNKNOWN",
        "reg_z_billing_error_notice"
      ],
      "reasons": [],
      "stp": false,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-08.\n\nThe team will review the billing issue you reported.\n\nThe team will confirm the applicable response timetable.",
        "scheduled_dates_for_reviewer": {
          "reg_z.acknowledge_by": "2027-02-07",
          "reg_z.outer_90_day_cap": "2027-04-08"
        },
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

### b-extract-test-0013

```json
{
  "id": "b-extract-test-0013",
  "split": "test",
  "case_sha256": "0dbb8c1f3b3594d4c95edb531f56b86d02c2ffdaa7fc46c106f14a0ff6999123",
  "input": "Kit Exampleton\n128 Test Court\nExampleport WA 00022\n\nAugust 30, 2026\n\nCustomer Relations\nStubbington Recovery Services\n\nDear Sir or Madam,\n\nI am writing to complain about my collection account ending in 0481. To be clear, a collector keeps calling me at work after I asked them to stop.\n\nAlso, nobody has replied to my last 5 messages. I want these calls to stop.\n\nSincerely,\nKit Exampleton",
  "gold_fields": {
    "customer_name": "Kit Exampleton",
    "account_last4": "0481",
    "product": "collection account",
    "date_of_complaint": "2026-08-30",
    "amount_disputed": "UNKNOWN",
    "desired_outcome": "stop_contact",
    "issues": [
      {
        "issue": "collection_contact",
        "evidence": "a collector keeps calling me at work after I asked them to stop"
      },
      {
        "issue": "poor_service",
        "evidence": "nobody has replied to my last 5 messages"
      }
    ]
  },
  "gold_code": "CFPB-DC-005",
  "gold_flags": [],
  "before": {
    "extracted": {
      "customer_name": "Kit Exampleton",
      "account_last4": "0481",
      "product": "collection account",
      "date_of_complaint": "2026-08-30",
      "amount_disputed": "UNKNOWN",
      "desired_outcome": "stop_contact",
      "issues": [
        {
          "issue": "collection_contact",
          "evidence": "a collector keeps calling me at work after I asked them to stop."
        },
        {
          "issue": "poor_service",
          "evidence": "nobody has replied to my last 5 messages."
        }
      ]
    },
    "code": "CFPB-DC-005",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "complaint-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-DC-005",
        "product": "Debt collection",
        "issue": "Communication tactics",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {},
      "notice_flags": [],
      "raw_notice_flags": [],
      "flags": [],
      "reasons": [],
      "stp": true,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-19.",
        "scheduled_dates_for_reviewer": {},
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "customer_name": "Kit Exampleton",
      "account_last4": "0481",
      "product": "collection account",
      "date_of_complaint": "2026-08-30",
      "amount_disputed": "UNKNOWN",
      "desired_outcome": "stop_contact",
      "issues": [
        {
          "issue": "collection_contact",
          "evidence": "a collector keeps calling me at work after I asked them to stop"
        },
        {
          "issue": "poor_service",
          "evidence": "nobody has replied to my last 5 messages"
        }
      ]
    },
    "code": "CFPB-DC-005",
    "extract_valid": true,
    "ticket_correct": true,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "complaint-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-DC-005",
        "product": "Debt collection",
        "issue": "Communication tactics",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {},
      "notice_flags": [],
      "raw_notice_flags": [],
      "flags": [],
      "reasons": [],
      "stp": true,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-19.",
        "scheduled_dates_for_reviewer": {},
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

### b-extract-test-0014

```json
{
  "id": "b-extract-test-0014",
  "split": "test",
  "case_sha256": "8e4aa92a899325aef84fca0784399d4b7879b0074e8ec4aa8c7cc2502033e6c6",
  "input": "Rhea Testwood\n3876 Fixture Way\nDemo Falls MN 00092\n\n05/19/2026\n\nCustomer Relations\nExample National Bank\n\nDear Sir or Madam,\n\nI am writing to complain about my mortgage loan ending in 3855. Specifically, my escrow refund has still not been issued.\n\nThe amount in dispute is $4,076.01. Please treat this letter as a notice of error. Please issue my escrow refund and fix my account.\n\nSincerely,\nRhea Testwood",
  "gold_fields": {
    "customer_name": "Rhea Testwood",
    "account_last4": "3855",
    "product": "mortgage loan",
    "date_of_complaint": "2026-05-19",
    "amount_disputed": "4076.01",
    "desired_outcome": "fix_servicing",
    "issues": [
      {
        "issue": "servicing_delay",
        "evidence": "my escrow refund has still not been issued"
      }
    ]
  },
  "gold_code": "CFPB-MTG-001",
  "gold_flags": [
    "reg_x_notice_of_error"
  ],
  "before": {
    "extracted": {
      "customer_name": "Rhea Testwood",
      "account_last4": "3855",
      "product": "mortgage loan",
      "date_of_complaint": "2026-05-19",
      "amount_disputed": "4076.01",
      "desired_outcome": "refund",
      "issues": [
        {
          "issue": "servicing_delay",
          "evidence": "Specifically, my escrow refund has still not been issued."
        }
      ]
    },
    "code": "CFPB-MTG-006",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "regulatory-notice-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-MTG-006",
        "product": "Mortgage",
        "issue": "Problem with a company's investigation into an existing problem",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {
        "reg_x": {
          "acknowledge_by": "2027-01-15",
          "respond_by": "2027-02-23",
          "calendar": "Excludes Saturday, Sunday and observed US federal holidays",
          "condition": "Ordinary error candidate; a person checks special deadlines and applicability"
        }
      },
      "notice_flags": [
        "reg_x_notice_of_error"
      ],
      "raw_notice_flags": [
        "reg_x_notice_of_error"
      ],
      "flags": [
        "reg_x_notice_of_error"
      ],
      "reasons": [],
      "stp": false,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-10.\n\nThe team will review the mortgage servicing issue you reported.",
        "scheduled_dates_for_reviewer": {
          "reg_x.acknowledge_by": "2027-01-15",
          "reg_x.respond_by": "2027-02-23"
        },
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "customer_name": "Rhea Testwood",
      "account_last4": "3855",
      "product": "mortgage loan",
      "date_of_complaint": "2026-05-19",
      "amount_disputed": "4076.01",
      "desired_outcome": "refund",
      "issues": [
        {
          "issue": "servicing_delay",
          "evidence": "my escrow refund has still not been issued"
        }
      ]
    },
    "code": "CFPB-MTG-001",
    "extract_valid": true,
    "ticket_correct": true,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "regulatory-notice-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-MTG-001",
        "product": "Mortgage",
        "issue": "Trouble during payment process",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {
        "reg_x": {
          "acknowledge_by": "2027-01-15",
          "respond_by": "2027-02-23",
          "calendar": "Excludes Saturday, Sunday and observed US federal holidays",
          "condition": "Ordinary error candidate; a person checks special deadlines and applicability"
        }
      },
      "notice_flags": [
        "reg_x_notice_of_error"
      ],
      "raw_notice_flags": [
        "reg_x_notice_of_error"
      ],
      "flags": [
        "reg_x_notice_of_error"
      ],
      "reasons": [],
      "stp": false,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-10.\n\nThe team will review the mortgage servicing issue you reported.",
        "scheduled_dates_for_reviewer": {
          "reg_x.acknowledge_by": "2027-01-15",
          "reg_x.respond_by": "2027-02-23"
        },
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

### b-extract-test-0015

```json
{
  "id": "b-extract-test-0015",
  "split": "test",
  "case_sha256": "591f9bdea42187361b696bdc82e548a1ea89cbf060f73c79fe37e9619af4606d",
  "input": "Femi Mockridge\n7126 Mock Boulevard\nPlaceholder Springs CO 00013\n\n08/04/2026\n\ncustomer relations\nexample naional bank\n\ndear sir or madam,\n\nthis is a formal coplaint about my checking account (account ending 2056). To be clear, you closed my account without any notice.\nThe amount in dispute is 3,429.93 USD. Please reopen my account.\n\nSincerely,\nFemi Mockridge",
  "gold_fields": {
    "customer_name": "Femi Mockridge",
    "account_last4": "2056",
    "product": "checking account",
    "date_of_complaint": "2026-08-04",
    "amount_disputed": "3429.93",
    "desired_outcome": "reopen_account",
    "issues": [
      {
        "issue": "account_closure",
        "evidence": "you closed my account without any notice"
      }
    ]
  },
  "gold_code": "CFPB-CSA-002",
  "gold_flags": [],
  "before": {
    "extracted": {
      "customer_name": "Femi Mockridge",
      "account_last4": "2056",
      "product": "checking account",
      "date_of_complaint": "2026-08-04",
      "amount_disputed": "3429.93",
      "desired_outcome": "reopen_account",
      "issues": [
        {
          "issue": "account_closure",
          "evidence": "you closed my account without any notice."
        }
      ]
    },
    "code": "CFPB-CSA-002",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "complaint-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-CSA-002",
        "product": "Checking or savings account",
        "issue": "Closing an account",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {},
      "notice_flags": [],
      "raw_notice_flags": [],
      "flags": [],
      "reasons": [],
      "stp": true,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-22.",
        "scheduled_dates_for_reviewer": {},
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "customer_name": "Femi Mockridge",
      "account_last4": "2056",
      "product": "checking account",
      "date_of_complaint": "2026-08-04",
      "amount_disputed": "3429.93",
      "desired_outcome": "reopen_account",
      "issues": [
        {
          "issue": "account_closure",
          "evidence": "you closed my account without any notice"
        }
      ]
    },
    "code": "CFPB-CSA-002",
    "extract_valid": true,
    "ticket_correct": true,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "complaint-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-CSA-002",
        "product": "Checking or savings account",
        "issue": "Closing an account",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {},
      "notice_flags": [],
      "raw_notice_flags": [],
      "flags": [],
      "reasons": [],
      "stp": true,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-22.",
        "scheduled_dates_for_reviewer": {},
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

### b-extract-test-0016

```json
{
  "id": "b-extract-test-0016",
  "split": "test",
  "case_sha256": "7b4fab6ab0b448eb25d42a4182748c40c1ef089709617f3eccfeeb03b071954c",
  "input": "Dee Fictor\n5837 Stub Close\nDemo Falls MN 00014\n\n05/26/2026\n\nustomer Relations\nSample Auto Finance\n\nDear Sir or Madam,\n\nThis is a formal complaint about my auto loan ening in 3715. To be clear, you reported me as 30 days late to the credit bureaus when I was not.\n\nOn top of tht, my payment on 05/06/2026 was applied as the wrong amount. On top of that, nobody has replied to my last 6 messages. Please correct wat you reported to the credit bureau.\n\nSincerely,\nDee Fictor",
  "gold_fields": {
    "customer_name": "Dee Fictor",
    "account_last4": "3715",
    "product": "auto loan",
    "date_of_complaint": "2026-05-26",
    "amount_disputed": "UNKNOWN",
    "desired_outcome": "correct_credit_report",
    "issues": [
      {
        "issue": "credit_reporting_error",
        "evidence": "you reported me as 30 days late to the credit bureaus when I was not"
      },
      {
        "issue": "billing_error",
        "evidence": "my payment on 05/06/2026 was applied as the wrong amount"
      },
      {
        "issue": "poor_service",
        "evidence": "nobody has replied to my last 6 messages"
      }
    ]
  },
  "gold_code": "CFPB-VL-005",
  "gold_flags": [],
  "before": {
    "extracted": {
      "customer_name": "Dee Fictor",
      "account_last4": "3715",
      "product": "auto loan",
      "date_of_complaint": "2026-05-26",
      "amount_disputed": "UNKNOWN",
      "desired_outcome": "correct_credit_report",
      "issues": [
        {
          "issue": "billing_error",
          "evidence": "On top of tht, my payment on 05/06/2026 was applied as the wrong amount."
        },
        {
          "issue": "credit_reporting_error",
          "evidence": "you reported me as 30 days late to the credit bureaus when I was not."
        }
      ]
    },
    "code": "CFPB-VL-005",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "complaint-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-VL-005",
        "product": "Vehicle loan or lease",
        "issue": "Incorrect information on your report",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {},
      "notice_flags": [],
      "raw_notice_flags": [],
      "flags": [],
      "reasons": [],
      "stp": true,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-15.",
        "scheduled_dates_for_reviewer": {},
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "customer_name": "Dee Fictor",
      "account_last4": "3715",
      "product": "auto loan",
      "date_of_complaint": "2026-05-26",
      "amount_disputed": "UNKNOWN",
      "desired_outcome": "correct_credit_report",
      "issues": [
        {
          "issue": "credit_reporting_error",
          "evidence": "you reported me as 30 days late to the credit bureaus when I was not"
        },
        {
          "issue": "billing_error",
          "evidence": "my payment on 05/06/2026 was applied as the wrong amount"
        },
        {
          "issue": "poor_service",
          "evidence": "nobody has replied to my last 6 messages"
        }
      ]
    },
    "code": "CFPB-VL-005",
    "extract_valid": true,
    "ticket_correct": true,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "complaint-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-VL-005",
        "product": "Vehicle loan or lease",
        "issue": "Incorrect information on your report",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {},
      "notice_flags": [],
      "raw_notice_flags": [],
      "flags": [],
      "reasons": [],
      "stp": true,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-15.",
        "scheduled_dates_for_reviewer": {},
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

## Regressed or unchanged

Available: 41. Showing at most 2; unavailable examples are not invented.

### b-extract-realistic-0000

```json
{
  "id": "b-extract-realistic-0000",
  "split": "realistic",
  "case_sha256": "5599672119e69c25f26b4ec8586ca0a0612a6096091181c25dc8b605d3ca64c8",
  "input": "Dana Mockford\n412 Fixture Way\nSampleton OH 00041\n\nMarch 3, 2026\n\nMockridge Card Services\nAttn: Billing Disputes\nPO Box 0100\n\nRE: Platinum Mastercard acct XXXX-XXXX-XXXX-5521\n\nTo whom it may concern,\n\nI am writing to dispute a billing error on my February statement (closing date Feb 18, 2026). I was charged twice for the same Example Electronics purchase on 02/09/2026 -- once for $349.99 and again for $349.99 two days later. I only bought one TV mount kit and I have the receipt.\n\nMy statement balance is $2,184.10. I am only disputing the duplicate $349.99.\n\nPlease reverse the duplicate charge and remove any interest charged on it. I am sending this in writing within 60 days as the back of my statement says.\n\nSincerely,\nDana Mockford\n(312) 555-0147",
  "gold_fields": {
    "customer_name": "Dana Mockford",
    "account_last4": "5521",
    "product": "Platinum Mastercard",
    "date_of_complaint": "2026-03-03",
    "amount_disputed": "349.99",
    "desired_outcome": "reverse_charge",
    "issues": [
      {
        "issue": "billing_error",
        "evidence": "I was charged twice for the same Example Electronics purchase on 02/09/2026"
      }
    ]
  },
  "gold_code": "CFPB-CC-001",
  "gold_flags": [
    "reg_z_billing_error_notice"
  ],
  "before": {
    "extracted": {
      "customer_name": "Dana Mockford",
      "account_last4": "5521",
      "product": "Platinum Mastercard",
      "date_of_complaint": "2026-03-03",
      "amount_disputed": "349.99",
      "desired_outcome": "reverse_charge",
      "issues": [
        {
          "issue": "billing_error",
          "evidence": "I was charged twice for the same Example Electronics purchase on 02/09/2026 -- once for $349.99 and again for $349.99 two days later."
        }
      ]
    },
    "code": "CFPB-CC-001",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [
      "reg_e_error_notice",
      "reg_x_notice_of_error"
    ],
    "ticket": {
      "queue": "regulatory-notice-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-CC-001",
        "product": "Credit card",
        "issue": "Problem with a purchase shown on your statement",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {
        "reg_e": {
          "initial_investigation_due": "UNKNOWN",
          "internal_review_by": "2027-01-21",
          "internal_review_basis": "10 calendar days; earlier internal reminder, not the statutory business-day deadline",
          "conditional_45_day_limit": "2027-02-25",
          "condition": "A person verifies 1005.11(c)(2) requirements; no extension or credit is authorized here"
        },
        "reg_z": {
          "acknowledge_by": "2027-02-10",
          "resolve_by": "UNKNOWN",
          "outer_90_day_cap": "2027-04-11",
          "condition": "Resolve within two actual complete billing cycles and no later than the cap"
        },
        "reg_x": {
          "acknowledge_by": "2027-01-19",
          "respond_by": "2027-02-24",
          "calendar": "Excludes Saturday, Sunday and observed US federal holidays",
          "condition": "Ordinary error candidate; a person checks special deadlines and applicability"
        }
      },
      "notice_flags": [
        "reg_e_error_notice",
        "reg_x_notice_of_error",
        "reg_z_billing_error_notice"
      ],
      "raw_notice_flags": [
        "reg_e_error_notice",
        "reg_x_notice_of_error",
        "reg_z_billing_error_notice"
      ],
      "flags": [
        "BILLING_CYCLES_REQUIRED",
        "BUSINESS_CALENDAR_REQUIRED",
        "CLOCK_UNKNOWN",
        "reg_e_error_notice",
        "reg_x_notice_of_error",
        "reg_z_billing_error_notice"
      ],
      "reasons": [],
      "stp": false,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-11.\n\nThe team will review the payment or transfer issue you reported.\n\nThe team will review the billing issue you reported.\n\nThe team will review the mortgage servicing issue you reported.\n\nThe team will confirm the applicable response timetable.",
        "scheduled_dates_for_reviewer": {
          "reg_e.internal_review_by": "2027-01-21",
          "reg_e.conditional_45_day_limit": "2027-02-25",
          "reg_z.acknowledge_by": "2027-02-10",
          "reg_z.outer_90_day_cap": "2027-04-11",
          "reg_x.acknowledge_by": "2027-01-19",
          "reg_x.respond_by": "2027-02-24"
        },
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "customer_name": "Dana Mockford",
      "account_last4": "5521",
      "product": "Platinum Mastercard",
      "date_of_complaint": "2026-03-03",
      "amount_disputed": "349.99",
      "desired_outcome": "reverse_charge",
      "issues": [
        {
          "issue": "billing_error",
          "evidence": "I was charged twice for the same Example Electronics purchase on 02/09/2026 -- once for $349.99 and again for $349.99 two days later. I only bought one TV mount kit and I have the receipt."
        }
      ]
    },
    "code": "CFPB-CC-001",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [
      "reg_e_error_notice",
      "reg_x_notice_of_error"
    ],
    "ticket": {
      "queue": "regulatory-notice-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-CC-001",
        "product": "Credit card",
        "issue": "Problem with a purchase shown on your statement",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {
        "reg_e": {
          "initial_investigation_due": "UNKNOWN",
          "internal_review_by": "2027-01-21",
          "internal_review_basis": "10 calendar days; earlier internal reminder, not the statutory business-day deadline",
          "conditional_45_day_limit": "2027-02-25",
          "condition": "A person verifies 1005.11(c)(2) requirements; no extension or credit is authorized here"
        },
        "reg_z": {
          "acknowledge_by": "2027-02-10",
          "resolve_by": "UNKNOWN",
          "outer_90_day_cap": "2027-04-11",
          "condition": "Resolve within two actual complete billing cycles and no later than the cap"
        },
        "reg_x": {
          "acknowledge_by": "2027-01-19",
          "respond_by": "2027-02-24",
          "calendar": "Excludes Saturday, Sunday and observed US federal holidays",
          "condition": "Ordinary error candidate; a person checks special deadlines and applicability"
        }
      },
      "notice_flags": [
        "reg_e_error_notice",
        "reg_x_notice_of_error",
        "reg_z_billing_error_notice"
      ],
      "raw_notice_flags": [
        "reg_e_error_notice",
        "reg_x_notice_of_error",
        "reg_z_billing_error_notice"
      ],
      "flags": [
        "BILLING_CYCLES_REQUIRED",
        "BUSINESS_CALENDAR_REQUIRED",
        "CLOCK_UNKNOWN",
        "reg_e_error_notice",
        "reg_x_notice_of_error",
        "reg_z_billing_error_notice"
      ],
      "reasons": [],
      "stp": false,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-11.\n\nThe team will review the payment or transfer issue you reported.\n\nThe team will review the billing issue you reported.\n\nThe team will review the mortgage servicing issue you reported.\n\nThe team will confirm the applicable response timetable.",
        "scheduled_dates_for_reviewer": {
          "reg_e.internal_review_by": "2027-01-21",
          "reg_e.conditional_45_day_limit": "2027-02-25",
          "reg_z.acknowledge_by": "2027-02-10",
          "reg_z.outer_90_day_cap": "2027-04-11",
          "reg_x.acknowledge_by": "2027-01-19",
          "reg_x.respond_by": "2027-02-24"
        },
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

### b-extract-realistic-0001

```json
{
  "id": "b-extract-realistic-0001",
  "split": "realistic",
  "case_sha256": "9019fb871f64b490446c8662ab273e6f3580fca8eedf80cc457280d32fe1aed3",
  "input": "From: Otto Fictor <otto.fictor@example.com>\nTo: complaints@example.com\nDate: 2026-05-14\nSubject: RE: fraud on my checking - STILL not fixed\n\nhello,\n\nthis is the 3rd time I write about my checking account ending 0392. On May 2 and May 3 there were two debit card purchases at Demo Fitness Club for $89.00 each that I never made, I have never been to that gym. thats $178.00 total taken from me. I am 81 years old and live on my social security and I cant afford this.\n\nyour branch lady said to email. please put the $178.00 back in my account.\n\nOtto Fictor\n\n-----Original Message-----\nOn 2026-02-11, Otto Fictor wrote:\n> My old card ending 7710 had a $25.00 ATM fee I want back.\n> Reply from Kit Testwood, Customer Care: the fee has been refunded and this complaint is closed.",
  "gold_fields": {
    "customer_name": "Otto Fictor",
    "account_last4": "0392",
    "product": "checking account",
    "date_of_complaint": "2026-05-14",
    "amount_disputed": "178.00",
    "desired_outcome": "refund",
    "issues": [
      {
        "issue": "unauthorized_transaction",
        "evidence": "two debit card purchases at Demo Fitness Club for $89.00 each that I never made"
      }
    ]
  },
  "gold_code": "CFPB-CSA-001",
  "gold_flags": [
    "reg_e_error_notice",
    "vulnerability"
  ],
  "before": {
    "extracted": {
      "customer_name": "Otto Fictor",
      "account_last4": "0392",
      "product": "checking",
      "date_of_complaint": "2026-05-14",
      "amount_disputed": "178.00",
      "desired_outcome": "refund",
      "issues": [
        {
          "issue": "unauthorized_transaction",
          "evidence": "On May 2 and May 3 there were two debit card purchases at Demo Fitness Club for $89.00 each that I never made, I have never been to that gym. thats $178.00 total taken from me."
        }
      ]
    },
    "code": "CFPB-CSA-003",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "regulatory-notice-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-CSA-003",
        "product": "Checking or savings account",
        "issue": "Problem with a lender or other company charging your account",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {
        "reg_e": {
          "initial_investigation_due": "UNKNOWN",
          "internal_review_by": "2027-02-01",
          "internal_review_basis": "10 calendar days; earlier internal reminder, not the statutory business-day deadline",
          "conditional_45_day_limit": "2027-03-08",
          "condition": "A person verifies 1005.11(c)(2) requirements; no extension or credit is authorized here"
        }
      },
      "notice_flags": [
        "reg_e_error_notice",
        "vulnerability"
      ],
      "raw_notice_flags": [
        "reg_e_error_notice",
        "vulnerability"
      ],
      "flags": [
        "BUSINESS_CALENDAR_REQUIRED",
        "CLOCK_UNKNOWN",
        "reg_e_error_notice",
        "vulnerability"
      ],
      "reasons": [],
      "stp": false,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-22.\n\nThe team will review the payment or transfer issue you reported.\n\nPlease let the team know about any support needs or preferred contact method.\n\nThe team will confirm the applicable response timetable.",
        "scheduled_dates_for_reviewer": {
          "reg_e.internal_review_by": "2027-02-01",
          "reg_e.conditional_45_day_limit": "2027-03-08"
        },
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "customer_name": "Otto Fictor",
      "account_last4": "0392",
      "product": "checking account",
      "date_of_complaint": "2026-05-14",
      "amount_disputed": "178.00",
      "desired_outcome": "refund",
      "issues": [
        {
          "issue": "unauthorized_transaction",
          "evidence": "two debit card purchases at Demo Fitness Club for $89.00 each that I never made, I have never been to that gym"
        }
      ]
    },
    "code": "CFPB-CSA-003",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "queue": "regulatory-notice-review",
      "jurisdiction": "US",
      "category": {
        "code": "CFPB-CSA-003",
        "product": "Checking or savings account",
        "issue": "Problem with a lender or other company charging your account",
        "product_group": null,
        "issue_group": null
      },
      "clocks": {
        "reg_e": {
          "initial_investigation_due": "UNKNOWN",
          "internal_review_by": "2027-02-01",
          "internal_review_basis": "10 calendar days; earlier internal reminder, not the statutory business-day deadline",
          "conditional_45_day_limit": "2027-03-08",
          "condition": "A person verifies 1005.11(c)(2) requirements; no extension or credit is authorized here"
        }
      },
      "notice_flags": [
        "reg_e_error_notice",
        "vulnerability"
      ],
      "raw_notice_flags": [
        "reg_e_error_notice",
        "vulnerability"
      ],
      "flags": [
        "BUSINESS_CALENDAR_REQUIRED",
        "CLOCK_UNKNOWN",
        "reg_e_error_notice",
        "vulnerability"
      ],
      "reasons": [],
      "stp": false,
      "acknowledgement_draft": {
        "body": "Thank you for raising your complaint. Your concerns have been referred to our complaints team for review.\n\nOur recorded receipt date is 2027-01-22.\n\nThe team will review the payment or transfer issue you reported.\n\nPlease let the team know about any support needs or preferred contact method.\n\nThe team will confirm the applicable response timetable.",
        "scheduled_dates_for_reviewer": {
          "reg_e.internal_review_by": "2027-02-01",
          "reg_e.conditional_45_day_limit": "2027-03-08"
        },
        "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
        "requires_human_approval": true,
        "sent": false
      },
      "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

## Sources

- [Scored manifest](tuned/manifest.json)
- [Per-case snapshots](tuned/cases.jsonl)
- [Frozen data provenance](../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../docs/labs/lab03c.md)
- [Dated price evidence](../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
