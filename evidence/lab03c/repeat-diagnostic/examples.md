# Lab 3C paired examples

The same deployments were sampled again. These are sampling diagnostics, not tuned wins or losses.

## Repeat disagreements: before incorrect, after correct

Available: 0. Showing at most 5; unavailable examples are not invented.

## Other repeat outcomes

Available: 96. Showing at most 2; unavailable examples are not invented.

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
      "product": "checking",
      "date_of_complaint": "2026-05-14",
      "amount_disputed": "178.00",
      "desired_outcome": "refund",
      "issues": [
        {
          "issue": "unauthorized_transaction",
          "evidence": "On May 2 and May 3 there were two debit card purchases at Demo Fitness Club for $89.00 each that I never made"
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

- [Scored manifest](../base-repeat/manifest.json)
- [Per-case snapshots](../base-repeat/cases.jsonl)
- [Frozen data provenance](../../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../../docs/labs/lab03c.md)
- [Dated price evidence](../../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
