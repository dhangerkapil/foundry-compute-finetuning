# Lab 3D paired examples

## Wins

Available: 63. Showing at most 5; unavailable examples are not invented.

### b-extract-realistic-0007

```json
{
  "id": "b-extract-realistic-0007",
  "split": "realistic",
  "case_sha256": "a5b70c9a39b86bcee9f7caba4f96d401257ba20712fd3ca36cb286f6e6db5dc4",
  "input": "From: nia.mockridge@example.com\nTo: claims@example.com\nDate: 01/20/2026\nSubject: water damage claim - policy HO-6620915\n\nHi,\n\nI'm reporting this today (Jan 20) but it happened over the weekend while we were away. On Saturday 01/17/2026 a pipe under the upstairs bathroom sink burst and water came through the kitchen ceiling. Our neighbor noticed water under the door Sunday morning; we don't know exactly what time it started.\n\nAddress is 57 Placeholder Avenue, Exampleport, WA 00088. Nobody was hurt. We have a plumber's quote of $2,350 for the pipe, the ceiling and floors are not estimated yet.\n\nPolicyholder: Nia Mockridge\nPhone (206) 555-0164",
  "gold_fields": {
    "policy_number": "HO-6620915",
    "insured_name": "Nia Mockridge",
    "date_of_loss": "2026-01-17",
    "time_of_loss": "UNKNOWN",
    "loss_location": "57 Placeholder Avenue, Exampleport, WA 00088",
    "loss_description": "a pipe under the upstairs bathroom sink burst and water came through the kitchen ceiling",
    "police_report_number": "UNKNOWN",
    "injuries": "no",
    "estimated_amount": "UNKNOWN",
    "contact_phone": "(206) 555-0164",
    "page_ref": "UNKNOWN"
  },
  "gold_code": "PRL-WTR-01",
  "gold_flags": [],
  "before": {
    "extracted": {
      "policy_number": "HO-6620915",
      "insured_name": "Nia Mockridge",
      "date_of_loss": "2026-01-17",
      "time_of_loss": "UNKNOWN",
      "loss_location": "57 Placeholder Avenue, Exampleport, WA 00088",
      "loss_description": "water damage claim",
      "police_report_number": "UNKNOWN",
      "injuries": "no",
      "estimated_amount": "2350.00",
      "contact_phone": "(206) 555-0164",
      "page_ref": "UNKNOWN"
    },
    "code": "PRL-WTR-01",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "fnol",
      "queue": "claims-intake-review",
      "flags": [],
      "reasons": [],
      "missing_fields": [],
      "inconsistencies": [],
      "source_references": {
        "policy_number": {
          "start": 109,
          "end": 119,
          "quote": "HO-6620915",
          "page": "UNKNOWN"
        },
        "insured_name": {
          "start": 614,
          "end": 627,
          "quote": "Nia Mockridge",
          "page": "UNKNOWN"
        },
        "loss_location": {
          "start": 440,
          "end": 484,
          "quote": "57 Placeholder Avenue, Exampleport, WA 00088",
          "page": "UNKNOWN"
        },
        "loss_description": {
          "start": 81,
          "end": 99,
          "quote": "water damage claim",
          "page": "UNKNOWN"
        },
        "contact_phone": {
          "start": 634,
          "end": 648,
          "quote": "(206) 555-0164",
          "page": "UNKNOWN"
        },
        "date_of_loss": {
          "start": 225,
          "end": 235,
          "quote": "01/17/2026",
          "page": "UNKNOWN"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "PRL-WTR-01",
      "stp": true,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "policy_number": "HO-6620915",
      "insured_name": "Nia Mockridge",
      "date_of_loss": "2026-01-17",
      "time_of_loss": "UNKNOWN",
      "loss_location": "57 Placeholder Avenue, Exampleport, WA 00088",
      "loss_description": "a pipe under the upstairs bathroom sink burst and water came through the kitchen ceiling",
      "police_report_number": "UNKNOWN",
      "injuries": "no",
      "estimated_amount": "2350.00",
      "contact_phone": "(206) 555-0164",
      "page_ref": "UNKNOWN"
    },
    "code": "PRL-WTR-01",
    "extract_valid": true,
    "ticket_correct": true,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "fnol",
      "queue": "claims-intake-review",
      "flags": [],
      "reasons": [],
      "missing_fields": [],
      "inconsistencies": [],
      "source_references": {
        "policy_number": {
          "start": 109,
          "end": 119,
          "quote": "HO-6620915",
          "page": "UNKNOWN"
        },
        "insured_name": {
          "start": 614,
          "end": 627,
          "quote": "Nia Mockridge",
          "page": "UNKNOWN"
        },
        "loss_location": {
          "start": 440,
          "end": 484,
          "quote": "57 Placeholder Avenue, Exampleport, WA 00088",
          "page": "UNKNOWN"
        },
        "loss_description": {
          "start": 236,
          "end": 324,
          "quote": "a pipe under the upstairs bathroom sink burst and water came through the kitchen ceiling",
          "page": "UNKNOWN"
        },
        "contact_phone": {
          "start": 634,
          "end": 648,
          "quote": "(206) 555-0164",
          "page": "UNKNOWN"
        },
        "date_of_loss": {
          "start": 225,
          "end": 235,
          "quote": "01/17/2026",
          "page": "UNKNOWN"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "PRL-WTR-01",
      "stp": true,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

### b-extract-realistic-0009

```json
{
  "id": "b-extract-realistic-0009",
  "split": "realistic",
  "case_sha256": "a3d921159050c1ad99f647ac25f830766d006e06015a251fb113fe48d56963c2",
  "input": "CALL NOTE | agent: Gus Pseudon | caller: Zora Quillfeather | 2026-08-25 14:30\n- caller gave ref HO-5512870 from an old letter -- NOT the policy, verified policy HO-5512807 on screen\n- insured Zora Quillfeather, home at 1402 Dummy Terrace, Notrealton, NC 00034\n- break-in sometime between 08/23/2026 10:00pm and 08/24/2026 7:00am, back door forced, laptop and jewelry stolen\n- note: prior claim 2024 (hail, roof) paid & closed, not related\n- Notrealton PD report NPD-884210\n- no one home, no injuries\n- caller unsure of total value, will send list\n- callback (919) 555-0102",
  "gold_fields": {
    "policy_number": "HO-5512807",
    "insured_name": "Zora Quillfeather",
    "date_of_loss": "UNKNOWN",
    "time_of_loss": "UNKNOWN",
    "loss_location": "1402 Dummy Terrace, Notrealton, NC 00034",
    "loss_description": "back door forced, laptop and jewelry stolen",
    "police_report_number": "NPD-884210",
    "injuries": "no",
    "estimated_amount": "UNKNOWN",
    "contact_phone": "(919) 555-0102",
    "page_ref": "UNKNOWN"
  },
  "gold_code": "PRL-CRM-01",
  "gold_flags": [
    "COMPLETENESS_REVIEW"
  ],
  "before": {
    "extracted": {
      "policy_number": "HO-5512807",
      "insured_name": "Zora Quillfeather",
      "date_of_loss": "UNKNOWN",
      "time_of_loss": "UNKNOWN",
      "loss_location": "1402 Dummy Terrace, Notrealton, NC 00034",
      "loss_description": "break-in sometime between 08/23/2026 10:00pm and 08/24/2026 7:00am, back door forced, laptop and jewelry stolen",
      "police_report_number": "NPD-884210",
      "injuries": "no",
      "estimated_amount": "UNKNOWN",
      "contact_phone": "(919) 555-0102",
      "page_ref": "UNKNOWN"
    },
    "code": "PRL-CRM-01",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "fnol",
      "queue": "intake-exception",
      "flags": [
        "COMPLETENESS_REVIEW"
      ],
      "reasons": [
        "missing required facts: date_of_loss"
      ],
      "missing_fields": [
        "date_of_loss"
      ],
      "inconsistencies": [],
      "source_references": {
        "policy_number": {
          "start": 161,
          "end": 171,
          "quote": "HO-5512807",
          "page": "UNKNOWN"
        },
        "insured_name": {
          "start": 41,
          "end": 58,
          "quote": "Zora Quillfeather",
          "page": "UNKNOWN"
        },
        "loss_location": {
          "start": 219,
          "end": 259,
          "quote": "1402 Dummy Terrace, Notrealton, NC 00034",
          "page": "UNKNOWN"
        },
        "loss_description": {
          "start": 262,
          "end": 373,
          "quote": "break-in sometime between 08/23/2026 10:00pm and 08/24/2026 7:00am, back door forced, laptop and jewelry stolen",
          "page": "UNKNOWN"
        },
        "contact_phone": {
          "start": 558,
          "end": 572,
          "quote": "(919) 555-0102",
          "page": "UNKNOWN"
        },
        "date_of_loss": null
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "PRL-CRM-01",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "policy_number": "HO-5512807",
      "insured_name": "Zora Quillfeather",
      "date_of_loss": "UNKNOWN",
      "time_of_loss": "UNKNOWN",
      "loss_location": "1402 Dummy Terrace, Notrealton, NC 00034",
      "loss_description": "back door forced, laptop and jewelry stolen",
      "police_report_number": "NPD-884210",
      "injuries": "no",
      "estimated_amount": "UNKNOWN",
      "contact_phone": "(919) 555-0102",
      "page_ref": "UNKNOWN"
    },
    "code": "PRL-CRM-01",
    "extract_valid": true,
    "ticket_correct": true,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "fnol",
      "queue": "intake-exception",
      "flags": [
        "COMPLETENESS_REVIEW"
      ],
      "reasons": [
        "missing required facts: date_of_loss"
      ],
      "missing_fields": [
        "date_of_loss"
      ],
      "inconsistencies": [],
      "source_references": {
        "policy_number": {
          "start": 161,
          "end": 171,
          "quote": "HO-5512807",
          "page": "UNKNOWN"
        },
        "insured_name": {
          "start": 41,
          "end": 58,
          "quote": "Zora Quillfeather",
          "page": "UNKNOWN"
        },
        "loss_location": {
          "start": 219,
          "end": 259,
          "quote": "1402 Dummy Terrace, Notrealton, NC 00034",
          "page": "UNKNOWN"
        },
        "loss_description": {
          "start": 330,
          "end": 373,
          "quote": "back door forced, laptop and jewelry stolen",
          "page": "UNKNOWN"
        },
        "contact_phone": {
          "start": 558,
          "end": 572,
          "quote": "(919) 555-0102",
          "page": "UNKNOWN"
        },
        "date_of_loss": null
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "PRL-CRM-01",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

### b-extract-test-0000

```json
{
  "id": "b-extract-test-0000",
  "split": "test",
  "case_sha256": "1fa8f3540998a4d0352838d8145f67410eabb2d4a2bf46c4c5bf9df9225ec8a9",
  "input": "From: cyrus41@example.com\nTo: submissions@example.com\nDate: 2026-10-01\nSubject: Submission - Placeholt Bakery Co. - Business owners policy\n\nHi team,\n\nPlease find attached our submission for Placeholt Bakery Co., Business owners policy.\nLine of business: Business owners policy\nProposed effective date: 2026-11-20\nRequested liability limit: $1,000,000.00 per occurrence.\nLargest single loss: 2025-2026 water damage, $88,109.21 paid.\n\nSCHEDULE OF LOCATIONS\nLoc | Address                                            | Occupancy | Construction   | TIV          \n----+----------------------------------------------------+-----------+----------------+--------------\n1   | 9748 Specimen Place, Testville, TX 00083           | Retail    | Fire resistive | $840,000.00  \n2   | 9455 Specimen Place, Placeholder Springs, CO 00060 | Retail    | Fire resistive | $400,000.00  \n    | TOTAL                                              |           |                | $1,240,000.00\n\nLOSS RUN (5 years, valued 2026-09-06)\nPolicy year | Claims | Paid       | Reserved \n------------+--------+------------+----------\n2021-2022   | 1      | $2,079.00  | $0.00    \n2022-2023   | 0      | $0.00      | $0.00    \n2023-2024   | 4      | $20,331.90 | $0.00    \n2024-2025   | 1      | $4,004.20  | $0.00    \n2025-2026   | 2      | $96,531.27 | $7,410.43\n\nThanks,\nCyrus Trialby\nFixtureson Risk Partners\n(512) 555-0183",
  "gold_fields": {
    "insured_name": "Placeholt Bakery Co.",
    "broker_name": "Fixtureson Risk Partners",
    "effective_date": "2026-11-20",
    "line_of_business": "Business owners policy",
    "total_insured_value": "1240000.00",
    "number_of_locations": "2",
    "loss_years_reported": "5",
    "total_paid_losses": "122946.37",
    "largest_single_loss": "88109.21",
    "requested_limit": "1000000.00"
  },
  "gold_code": "LOB-BOP",
  "gold_flags": [],
  "before": {
    "extracted": {
      "insured_name": "Placeholt Bakery Co.",
      "broker_name": "Fixtureson Risk Partners",
      "effective_date": "2026-11-20",
      "line_of_business": "Business owners policy",
      "total_insured_value": "1240000.00",
      "number_of_locations": "2",
      "loss_years_reported": "5",
      "total_paid_losses": "122946.37",
      "largest_single_loss": "96531.27",
      "requested_limit": "1000000.00"
    },
    "code": "LOB-BOP",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "submission",
      "queue": "submission-intake-review",
      "flags": [
        "APPETITE_HUMAN_REVIEW"
      ],
      "reasons": [
        "appetite advisory: manual_review"
      ],
      "missing_fields": [],
      "inconsistencies": [],
      "source_references": {
        "insured_name": {
          "start": 93,
          "end": 113,
          "quote": "Placeholt Bakery Co.",
          "page": "UNKNOWN"
        },
        "broker_name": {
          "start": 1349,
          "end": 1373,
          "quote": "Fixtureson Risk Partners",
          "page": "UNKNOWN"
        },
        "line_of_business": {
          "start": 116,
          "end": 138,
          "quote": "Business owners policy",
          "page": "UNKNOWN"
        },
        "effective_date": {
          "start": 302,
          "end": 312,
          "quote": "2026-11-20",
          "page": "UNKNOWN"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "LOB-BOP",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
      "appetite_advisory": {
        "recommendation": "manual_review",
        "reason_codes": [
          "STANDARD_REVIEW"
        ]
      }
    },
    "appetite_output": "{\n  \"recommendation\": \"manual_review\",\n  \"reason_codes\": [\n    \"STANDARD_REVIEW\"\n  ]\n}",
    "appetite_evaluation": {
      "valid": true,
      "correct": true,
      "recommendation_correct": true,
      "prediction": {
        "recommendation": "manual_review",
        "reason_codes": [
          "STANDARD_REVIEW"
        ]
      },
      "gold": {
        "recommendation": "manual_review",
        "reason_codes": [
          "STANDARD_REVIEW"
        ]
      },
      "errors": []
    }
  },
  "after": {
    "extracted": {
      "insured_name": "Placeholt Bakery Co.",
      "broker_name": "Fixtureson Risk Partners",
      "effective_date": "2026-11-20",
      "line_of_business": "Business owners policy",
      "total_insured_value": "1240000.00",
      "number_of_locations": "2",
      "loss_years_reported": "5",
      "total_paid_losses": "122946.37",
      "largest_single_loss": "88109.21",
      "requested_limit": "1000000.00"
    },
    "code": "LOB-BOP",
    "extract_valid": true,
    "ticket_correct": true,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "submission",
      "queue": "submission-intake-review",
      "flags": [
        "APPETITE_HUMAN_REVIEW"
      ],
      "reasons": [
        "appetite advisory: manual_review"
      ],
      "missing_fields": [],
      "inconsistencies": [],
      "source_references": {
        "insured_name": {
          "start": 93,
          "end": 113,
          "quote": "Placeholt Bakery Co.",
          "page": "UNKNOWN"
        },
        "broker_name": {
          "start": 1349,
          "end": 1373,
          "quote": "Fixtureson Risk Partners",
          "page": "UNKNOWN"
        },
        "line_of_business": {
          "start": 116,
          "end": 138,
          "quote": "Business owners policy",
          "page": "UNKNOWN"
        },
        "effective_date": {
          "start": 302,
          "end": 312,
          "quote": "2026-11-20",
          "page": "UNKNOWN"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "LOB-BOP",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
      "appetite_advisory": {
        "recommendation": "manual_review",
        "reason_codes": [
          "STANDARD_REVIEW"
        ]
      }
    },
    "appetite_output": "{\n  \"recommendation\": \"manual_review\",\n  \"reason_codes\": [\n    \"STANDARD_REVIEW\"\n  ]\n}",
    "appetite_evaluation": {
      "valid": true,
      "correct": true,
      "recommendation_correct": true,
      "prediction": {
        "recommendation": "manual_review",
        "reason_codes": [
          "STANDARD_REVIEW"
        ]
      },
      "gold": {
        "recommendation": "manual_review",
        "reason_codes": [
          "STANDARD_REVIEW"
        ]
      },
      "errors": []
    }
  }
}
```

### b-extract-test-0003

```json
{
  "id": "b-extract-test-0003",
  "split": "test",
  "case_sha256": "cbeae4ebfb91da85da38ff32ee911245ee2efbe6cc823a4215c791406df026e4",
  "input": "From: zora67@example.net\nTo: submissions@example.com\nDate: 06/15/2026\nSubject: Submission - Specimen Contracting Co. - Inland marine\n\nHi team,\n\nPlease find attached our submission for Specimen Contracting Co., Inland marine.\nLine of business: Inland marine\nRequested limit: $1,000,000.00 any one occurrence.\n\nSCHEDULE OF LOCATIONS\nLoc | Address                                   | Kept at | Equipment value\n----+-------------------------------------------+---------+----------------\n1   | 5158 Demo Drive, Notrealton, NC 00074     | Office  | $950,000.00    \n2   | 1252 Synthetic Road, Synthfield, IL 00016 | Office  | $580,000.00    \n    | TOTAL                                     |         | $1,530,000.00  \n\nLOSS RUN (3 years, valued 06/10/2026)\nPolicy year | Claims | Paid       | Reserved  | Incurred  \n------------+--------+------------+-----------+-----------\n2023-2024   | 0      | $0.00      | $0.00     | $0.00     \n2024-2025   | 2      | $80,394.86 | $0.00     | $80,394.86\n2025-2026   | 4      | $16,627.87 | $4,361.46 | $20,989.33\n\nThanks,\nZora Trialby\nNullberg & Co Insurance Brokers\n(312) 555-0157",
  "gold_fields": {
    "insured_name": "Specimen Contracting Co.",
    "broker_name": "Nullberg & Co Insurance Brokers",
    "effective_date": "UNKNOWN",
    "line_of_business": "Inland marine",
    "total_insured_value": "1530000.00",
    "number_of_locations": "2",
    "loss_years_reported": "3",
    "total_paid_losses": "97022.73",
    "largest_single_loss": "UNKNOWN",
    "requested_limit": "1000000.00"
  },
  "gold_code": "LOB-IM",
  "gold_flags": [
    "COMPLETENESS_REVIEW"
  ],
  "before": {
    "extracted": {
      "insured_name": "Specimen Contracting Co.",
      "broker_name": "Nullberg & Co Insurance Brokers",
      "effective_date": "UNKNOWN",
      "line_of_business": "Inland marine",
      "total_insured_value": "1530000.00",
      "number_of_locations": "2",
      "loss_years_reported": "3",
      "total_paid_losses": "97022.73",
      "largest_single_loss": "80394.86",
      "requested_limit": "1000000.00"
    },
    "code": "LOB-IM",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "submission",
      "queue": "intake-exception",
      "flags": [
        "APPETITE_HUMAN_REVIEW",
        "COMPLETENESS_REVIEW"
      ],
      "reasons": [
        "missing required facts: effective_date",
        "appetite advisory: request_information"
      ],
      "missing_fields": [
        "effective_date"
      ],
      "inconsistencies": [],
      "source_references": {
        "insured_name": {
          "start": 92,
          "end": 116,
          "quote": "Specimen Contracting Co.",
          "page": "UNKNOWN"
        },
        "broker_name": {
          "start": 1067,
          "end": 1098,
          "quote": "Nullberg & Co Insurance Brokers",
          "page": "UNKNOWN"
        },
        "line_of_business": {
          "start": 119,
          "end": 132,
          "quote": "Inland marine",
          "page": "UNKNOWN"
        },
        "effective_date": null
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "LOB-IM",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
      "appetite_advisory": {
        "recommendation": "request_information",
        "reason_codes": [
          "MISSING_INFORMATION"
        ]
      }
    },
    "appetite_output": "{\n  \"recommendation\": \"request_information\",\n  \"reason_codes\": [\n    \"MISSING_INFORMATION\"\n  ]\n}",
    "appetite_evaluation": {
      "valid": true,
      "correct": true,
      "recommendation_correct": true,
      "prediction": {
        "recommendation": "request_information",
        "reason_codes": [
          "MISSING_INFORMATION"
        ]
      },
      "gold": {
        "recommendation": "request_information",
        "reason_codes": [
          "MISSING_INFORMATION"
        ]
      },
      "errors": []
    }
  },
  "after": {
    "extracted": {
      "insured_name": "Specimen Contracting Co.",
      "broker_name": "Nullberg & Co Insurance Brokers",
      "effective_date": "UNKNOWN",
      "line_of_business": "Inland marine",
      "total_insured_value": "1530000.00",
      "number_of_locations": "2",
      "loss_years_reported": "3",
      "total_paid_losses": "97022.73",
      "largest_single_loss": "UNKNOWN",
      "requested_limit": "1000000.00"
    },
    "code": "LOB-IM",
    "extract_valid": true,
    "ticket_correct": true,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "submission",
      "queue": "intake-exception",
      "flags": [
        "APPETITE_HUMAN_REVIEW",
        "COMPLETENESS_REVIEW"
      ],
      "reasons": [
        "missing required facts: effective_date, largest_single_loss",
        "appetite advisory: request_information"
      ],
      "missing_fields": [
        "effective_date",
        "largest_single_loss"
      ],
      "inconsistencies": [],
      "source_references": {
        "insured_name": {
          "start": 92,
          "end": 116,
          "quote": "Specimen Contracting Co.",
          "page": "UNKNOWN"
        },
        "broker_name": {
          "start": 1067,
          "end": 1098,
          "quote": "Nullberg & Co Insurance Brokers",
          "page": "UNKNOWN"
        },
        "line_of_business": {
          "start": 119,
          "end": 132,
          "quote": "Inland marine",
          "page": "UNKNOWN"
        },
        "effective_date": null
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "LOB-IM",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
      "appetite_advisory": {
        "recommendation": "request_information",
        "reason_codes": [
          "MISSING_INFORMATION"
        ]
      }
    },
    "appetite_output": "{\n  \"recommendation\": \"request_information\",\n  \"reason_codes\": [\n    \"MISSING_INFORMATION\"\n  ]\n}",
    "appetite_evaluation": {
      "valid": true,
      "correct": true,
      "recommendation_correct": true,
      "prediction": {
        "recommendation": "request_information",
        "reason_codes": [
          "MISSING_INFORMATION"
        ]
      },
      "gold": {
        "recommendation": "request_information",
        "reason_codes": [
          "MISSING_INFORMATION"
        ]
      },
      "errors": []
    }
  }
}
```

### b-extract-test-0006

```json
{
  "id": "b-extract-test-0006",
  "split": "test",
  "case_sha256": "c08d10809619ca3834d03672e19fd3c2cb4d29cf4791a46995b7a775b88e1bc4",
  "input": "From: quin14@example.org\nTo: submissions@example.com\nDate: October 12, 2026\nSubject: Submission - Mockford Hardware Co. - Commercial property\n\n[page 1]\nHi team,\n\nPlease find attached our submission for Mockford Hardware Co., Commercial property.\nLine of business: Commercial property\nProposed effective date: December 1, 2026\nRequesting a loss limit of $7,500,000.00 per occurrence.\nLargest single loss: 2023-2024 wind damage, $44,398.36 paid.\n\nThanks,\nQuin Synthby\nExampleton & Co Insurance Brokers\n(612) 555-0181\n\n[page 2]\nSCHEDULE OF LOCATIONS\nLoc | Address                                      | Occupancy | Construction    | TIV          \n----+----------------------------------------------+-----------+-----------------+--------------\n1   | 5531 Dummy Terrace, Mockburg, PA 00058       | Warehouse | Non-combustible | $790,000.00  \n2   | 9877 Mock Boulevard, Synthfield, IL 00028    | Retail    | Non-combustible | $2,690,000.00\n3   | 3650 Demo Drive, Stubbsville, GA 00022       | Retail    | Frame           | $260,000.00  \n4   | 9338 Placeholder Avenue, Testville, TX 00043 | Retail    | Non-combustible | $1,390,000.00\n5   | 1812 Demo Drive, Notrealton, NC 00021        | Warehouse | Non-combustible | $1,980,000.00\n6   | 2220 Specimen Place, Synthfield, IL 00031    | Retail    | Fire resistive  | $3,740,000.00\n\n[page 3]\nLOSS RUN (5 years, valued October 3, 2026)\nPolicy year | Claims | Paid       | Reserved | Incurred  \n------------+--------+------------+----------+-----------\n2021-2022   | 3      | $16,660.67 | $0.00    | $16,660.67\n2022-2023   | 0      | $0.00      | $0.00    | $0.00     \n2023-2024   | 3      | $54,346.72 | $0.00    | $54,346.72\n2024-2025   | 1      | $8,397.57  | $0.00    | $8,397.57 \n2025-2026   | 0      | $0.00      | $0.00    | $0.00",
  "gold_fields": {
    "insured_name": "Mockford Hardware Co.",
    "broker_name": "Exampleton & Co Insurance Brokers",
    "effective_date": "2026-12-01",
    "line_of_business": "Commercial property",
    "total_insured_value": "10850000.00",
    "number_of_locations": "6",
    "loss_years_reported": "5",
    "total_paid_losses": "79404.96",
    "largest_single_loss": "44398.36",
    "requested_limit": "7500000.00"
  },
  "gold_code": "LOB-CP",
  "gold_flags": [],
  "before": {
    "extracted": {
      "insured_name": "Mockford Hardware Co.",
      "broker_name": "Exampleton & Co Insurance Brokers",
      "effective_date": "2026-12-01",
      "line_of_business": "Commercial property",
      "total_insured_value": "10850000.00",
      "number_of_locations": "6",
      "loss_years_reported": "5",
      "total_paid_losses": "79404.96",
      "largest_single_loss": "54346.72",
      "requested_limit": "7500000.00"
    },
    "code": "LOB-CP",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "submission",
      "queue": "submission-specialist-review",
      "flags": [
        "APPETITE_HUMAN_REVIEW"
      ],
      "reasons": [
        "appetite advisory: refer"
      ],
      "missing_fields": [],
      "inconsistencies": [],
      "source_references": {
        "insured_name": {
          "start": 98,
          "end": 119,
          "quote": "Mockford Hardware Co.",
          "page": "UNKNOWN"
        },
        "broker_name": {
          "start": 466,
          "end": 499,
          "quote": "Exampleton & Co Insurance Brokers",
          "page": "p1"
        },
        "line_of_business": {
          "start": 122,
          "end": 141,
          "quote": "Commercial property",
          "page": "UNKNOWN"
        },
        "effective_date": {
          "start": 309,
          "end": 325,
          "quote": "December 1, 2026",
          "page": "p1"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "LOB-CP",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
      "appetite_advisory": {
        "recommendation": "refer",
        "reason_codes": [
          "LARGE_REQUEST"
        ]
      }
    },
    "appetite_output": "{\n  \"recommendation\": \"refer\",\n  \"reason_codes\": [\n    \"LARGE_REQUEST\"\n  ]\n}",
    "appetite_evaluation": {
      "valid": true,
      "correct": true,
      "recommendation_correct": true,
      "prediction": {
        "recommendation": "refer",
        "reason_codes": [
          "LARGE_REQUEST"
        ]
      },
      "gold": {
        "recommendation": "refer",
        "reason_codes": [
          "LARGE_REQUEST"
        ]
      },
      "errors": []
    }
  },
  "after": {
    "extracted": {
      "insured_name": "Mockford Hardware Co.",
      "broker_name": "Exampleton & Co Insurance Brokers",
      "effective_date": "2026-12-01",
      "line_of_business": "Commercial property",
      "total_insured_value": "10850000.00",
      "number_of_locations": "6",
      "loss_years_reported": "5",
      "total_paid_losses": "79404.96",
      "largest_single_loss": "44398.36",
      "requested_limit": "7500000.00"
    },
    "code": "LOB-CP",
    "extract_valid": true,
    "ticket_correct": true,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "submission",
      "queue": "submission-specialist-review",
      "flags": [
        "APPETITE_HUMAN_REVIEW"
      ],
      "reasons": [
        "appetite advisory: refer"
      ],
      "missing_fields": [],
      "inconsistencies": [],
      "source_references": {
        "insured_name": {
          "start": 98,
          "end": 119,
          "quote": "Mockford Hardware Co.",
          "page": "UNKNOWN"
        },
        "broker_name": {
          "start": 466,
          "end": 499,
          "quote": "Exampleton & Co Insurance Brokers",
          "page": "p1"
        },
        "line_of_business": {
          "start": 122,
          "end": 141,
          "quote": "Commercial property",
          "page": "UNKNOWN"
        },
        "effective_date": {
          "start": 309,
          "end": 325,
          "quote": "December 1, 2026",
          "page": "p1"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "LOB-CP",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
      "appetite_advisory": {
        "recommendation": "refer",
        "reason_codes": [
          "LARGE_REQUEST"
        ]
      }
    },
    "appetite_output": "{\n  \"recommendation\": \"refer\",\n  \"reason_codes\": [\n    \"LARGE_REQUEST\"\n  ]\n}",
    "appetite_evaluation": {
      "valid": true,
      "correct": true,
      "recommendation_correct": true,
      "prediction": {
        "recommendation": "refer",
        "reason_codes": [
          "LARGE_REQUEST"
        ]
      },
      "gold": {
        "recommendation": "refer",
        "reason_codes": [
          "LARGE_REQUEST"
        ]
      },
      "errors": []
    }
  }
}
```

## Regressed or unchanged

Available: 97. Showing at most 2; unavailable examples are not invented.

### b-extract-realistic-0008

```json
{
  "id": "b-extract-realistic-0008",
  "split": "realistic",
  "case_sha256": "7d85e7bb480ce5ebadb25f479320ed507166600e577fc757572217c2465bafb4",
  "input": "FIRST NOTICE OF LOSS - ONLINE FORM\n[page 1]\nPolicy number: PA-2093384\nNamed insured: Kemi Trialby\nVehicle: 2019 sedan, VIN on file\nEmail: kemi.trialby@example.com\nMobile: (612) 555-0133\n\n[page 2]\nDate of loss: 2026-06-30\nTime of loss: 19:20\nWhere did it happen: 75 Sample Lane, Demo Falls, MN 00071 (parked in driveway)\nWhat happened: hail storm, dents across hood and roof, cracked sunroof\nWas anyone injured? No\nPolice report: n/a\n\n[page 3]\nEstimated repair cost: $6,800.00 (body shop quote attached)\nSubmitted 2026-07-01 08:02",
  "gold_fields": {
    "policy_number": "PA-2093384",
    "insured_name": "Kemi Trialby",
    "date_of_loss": "2026-06-30",
    "time_of_loss": "19:20",
    "loss_location": "75 Sample Lane, Demo Falls, MN 00071",
    "loss_description": "hail storm, dents across hood and roof, cracked sunroof",
    "police_report_number": "UNKNOWN",
    "injuries": "no",
    "estimated_amount": "6800.00",
    "contact_phone": "(612) 555-0133",
    "page_ref": "p2"
  },
  "gold_code": "PRL-WTH-04",
  "gold_flags": [],
  "before": {
    "extracted": {
      "policy_number": "PA-2093384",
      "insured_name": "Kemi Trialby",
      "date_of_loss": "2026-06-30",
      "time_of_loss": "19:20",
      "loss_location": "75 Sample Lane, Demo Falls, MN 00071 (parked in driveway)",
      "loss_description": "hail storm, dents across hood and roof, cracked sunroof",
      "police_report_number": "n/a",
      "injuries": "no",
      "estimated_amount": "6800.00",
      "contact_phone": "(612) 555-0133",
      "page_ref": "p2"
    },
    "code": "PRL-WTH-04",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "fnol",
      "queue": "claims-intake-review",
      "flags": [],
      "reasons": [],
      "missing_fields": [],
      "inconsistencies": [],
      "source_references": {
        "policy_number": {
          "start": 59,
          "end": 69,
          "quote": "PA-2093384",
          "page": "p1"
        },
        "insured_name": {
          "start": 85,
          "end": 97,
          "quote": "Kemi Trialby",
          "page": "p1"
        },
        "loss_location": {
          "start": 262,
          "end": 319,
          "quote": "75 Sample Lane, Demo Falls, MN 00071 (parked in driveway)",
          "page": "p2"
        },
        "loss_description": {
          "start": 335,
          "end": 390,
          "quote": "hail storm, dents across hood and roof, cracked sunroof",
          "page": "p2"
        },
        "contact_phone": {
          "start": 171,
          "end": 185,
          "quote": "(612) 555-0133",
          "page": "p1"
        },
        "date_of_loss": {
          "start": 210,
          "end": 220,
          "quote": "2026-06-30",
          "page": "p2"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "PRL-WTH-04",
      "stp": true,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "policy_number": "PA-2093384",
      "insured_name": "Kemi Trialby",
      "date_of_loss": "2026-06-30",
      "time_of_loss": "19:20",
      "loss_location": "75 Sample Lane, Demo Falls, MN 00071 (parked in driveway)",
      "loss_description": "hail storm, dents across hood and roof, cracked sunroof",
      "police_report_number": "UNKNOWN",
      "injuries": "no",
      "estimated_amount": "6800.00",
      "contact_phone": "(612) 555-0133",
      "page_ref": "p2"
    },
    "code": "PRL-WTH-04",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "fnol",
      "queue": "claims-intake-review",
      "flags": [],
      "reasons": [],
      "missing_fields": [],
      "inconsistencies": [],
      "source_references": {
        "policy_number": {
          "start": 59,
          "end": 69,
          "quote": "PA-2093384",
          "page": "p1"
        },
        "insured_name": {
          "start": 85,
          "end": 97,
          "quote": "Kemi Trialby",
          "page": "p1"
        },
        "loss_location": {
          "start": 262,
          "end": 319,
          "quote": "75 Sample Lane, Demo Falls, MN 00071 (parked in driveway)",
          "page": "p2"
        },
        "loss_description": {
          "start": 335,
          "end": 390,
          "quote": "hail storm, dents across hood and roof, cracked sunroof",
          "page": "p2"
        },
        "contact_phone": {
          "start": 171,
          "end": 185,
          "quote": "(612) 555-0133",
          "page": "p1"
        },
        "date_of_loss": {
          "start": 210,
          "end": 220,
          "quote": "2026-06-30",
          "page": "p2"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "PRL-WTH-04",
      "stp": true,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

### b-extract-realistic-0011

```json
{
  "id": "b-extract-realistic-0011",
  "split": "realistic",
  "case_sha256": "198f523da3506948664e288bdbf58354f016eef138ab62de4af480544d6f354a",
  "input": "From: jory.stubbington@example.com\nTo: submissions@example.com\nDate: 03/02/2026\nSubject: New biz - Templeby Cold Storage LLC - Commercial Property eff 5/1\n\n[page 1]\nHi all,\n\nAttached is a new business submission for Templeby Cold Storage LLC. They are looking for Commercial Property, proposed effective date 05/01/2026, current carrier non-renewing (exiting class). Requesting a blanket limit of $14,750,000.\n\nLargest loss in the period was the 2023-24 ammonia line rupture at Loc 2, $212,400 paid, closed.\n\nJory Stubbington\nStubbington & Co Insurance Brokers\n600 Test Court, Mockburg, PA 00019\n(215) 555-0111\n\n[page 2]\nSCHEDULE OF LOCATIONS\nLoc | Address                                   | Occupancy    | Construction    | TIV\n1   | 1180 Fixture Way, Mockburg, PA 00022      | Cold storage | Non-combustible | $6,200,000\n2   | 44 Demo Drive, Mockburg, PA 00022         | Cold storage | Non-combustible | $7,900,000\n3   | 310 Stub Close, Sampleton, OH 00045       | Office       | Joisted masonry | $650,000\n    | TOTAL                                     |              |                 | $14,750,000\n\n[page 3]\nLOSS RUN (valued 02/15/2026)\nPolicy year | Claims | Paid      | Reserved\n2021-2022   | 1      | $8,120    | $0\n2022-2023   | 0      | $0        | $0\n2023-2024   | 2      | $219,950  | $0\n2024-2025   | 1      | $3,300    | $12,000\n2025-2026   | 0      | $0        | $0",
  "gold_fields": {
    "insured_name": "Templeby Cold Storage LLC",
    "broker_name": "Stubbington & Co Insurance Brokers",
    "effective_date": "2026-05-01",
    "line_of_business": "Commercial Property",
    "total_insured_value": "14750000.00",
    "number_of_locations": "3",
    "loss_years_reported": "5",
    "total_paid_losses": "231370.00",
    "largest_single_loss": "212400.00",
    "requested_limit": "14750000.00"
  },
  "gold_code": "LOB-CP",
  "gold_flags": [],
  "before": {
    "extracted": {
      "insured_name": "Templeby Cold Storage LLC",
      "broker_name": "Stubbington & Co Insurance Brokers",
      "effective_date": "2026-05-01",
      "line_of_business": "Commercial Property",
      "total_insured_value": "14750000.00",
      "number_of_locations": "3",
      "loss_years_reported": "5",
      "total_paid_losses": "231370.00",
      "largest_single_loss": "219950.00",
      "requested_limit": "14750000.00"
    },
    "code": "LOB-CP",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "submission",
      "queue": "submission-information-review",
      "flags": [
        "APPETITE_HUMAN_REVIEW"
      ],
      "reasons": [
        "appetite advisory: request_information"
      ],
      "missing_fields": [],
      "inconsistencies": [],
      "source_references": {
        "insured_name": {
          "start": 99,
          "end": 124,
          "quote": "Templeby Cold Storage LLC",
          "page": "UNKNOWN"
        },
        "broker_name": {
          "start": 526,
          "end": 560,
          "quote": "Stubbington & Co Insurance Brokers",
          "page": "p1"
        },
        "line_of_business": {
          "start": 127,
          "end": 146,
          "quote": "Commercial Property",
          "page": "UNKNOWN"
        },
        "effective_date": {
          "start": 309,
          "end": 319,
          "quote": "05/01/2026",
          "page": "p1"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "LOB-CP",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
      "appetite_advisory": {
        "recommendation": "request_information",
        "reason_codes": [
          "MISSING_INFORMATION"
        ]
      }
    },
    "appetite_output": "{\n  \"recommendation\": \"request_information\",\n  \"reason_codes\": [\n    \"MISSING_INFORMATION\"\n  ]\n}",
    "appetite_evaluation": {
      "valid": true,
      "correct": false,
      "recommendation_correct": false,
      "prediction": {
        "recommendation": "request_information",
        "reason_codes": [
          "MISSING_INFORMATION"
        ]
      },
      "gold": {
        "recommendation": "refer",
        "reason_codes": [
          "LARGE_LOSS",
          "LARGE_REQUEST"
        ]
      },
      "errors": []
    }
  },
  "after": {
    "extracted": {
      "insured_name": "Templeby Cold Storage LLC",
      "broker_name": "Stubbington & Co Insurance Brokers",
      "effective_date": "2026-05-01",
      "line_of_business": "Commercial Property",
      "total_insured_value": "14750000.00",
      "number_of_locations": "3",
      "loss_years_reported": "5",
      "total_paid_losses": "231370.00",
      "largest_single_loss": "212400.00",
      "requested_limit": "14750000.00"
    },
    "code": "LOB-CP",
    "extract_valid": true,
    "ticket_correct": false,
    "flags_missed": [],
    "flags_extra": [],
    "ticket": {
      "subtask": "submission",
      "queue": "submission-information-review",
      "flags": [
        "APPETITE_HUMAN_REVIEW"
      ],
      "reasons": [
        "appetite advisory: request_information"
      ],
      "missing_fields": [],
      "inconsistencies": [],
      "source_references": {
        "insured_name": {
          "start": 99,
          "end": 124,
          "quote": "Templeby Cold Storage LLC",
          "page": "UNKNOWN"
        },
        "broker_name": {
          "start": 526,
          "end": 560,
          "quote": "Stubbington & Co Insurance Brokers",
          "page": "p1"
        },
        "line_of_business": {
          "start": 127,
          "end": 146,
          "quote": "Commercial Property",
          "page": "UNKNOWN"
        },
        "effective_date": {
          "start": 309,
          "end": 319,
          "quote": "05/01/2026",
          "page": "p1"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "LOB-CP",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
      "appetite_advisory": {
        "recommendation": "request_information",
        "reason_codes": [
          "MISSING_INFORMATION"
        ]
      }
    },
    "appetite_output": "{\n  \"recommendation\": \"request_information\",\n  \"reason_codes\": [\n    \"MISSING_INFORMATION\"\n  ]\n}",
    "appetite_evaluation": {
      "valid": true,
      "correct": false,
      "recommendation_correct": false,
      "prediction": {
        "recommendation": "request_information",
        "reason_codes": [
          "MISSING_INFORMATION"
        ]
      },
      "gold": {
        "recommendation": "refer",
        "reason_codes": [
          "LARGE_LOSS",
          "LARGE_REQUEST"
        ]
      },
      "errors": []
    }
  }
}
```

## Sources

- [Scored manifest](tuned/manifest.json)
- [Per-case snapshots](tuned/cases.jsonl)
- [Frozen data provenance](../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../docs/labs/lab03d.md)
- [Dated price evidence](../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
