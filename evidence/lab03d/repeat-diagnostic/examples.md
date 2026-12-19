# Lab 3D paired examples

The same deployments were sampled again. These are sampling diagnostics, not tuned wins or losses.

## Repeat disagreements: before incorrect, after correct

Available: 26. Showing at most 5; unavailable examples are not invented.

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

### b-extract-test-0018

```json
{
  "id": "b-extract-test-0018",
  "split": "test",
  "case_sha256": "e497a0538a179270dd2414107b7154da49f4bb838314354d6fa755ad2be335e7",
  "input": "CALL NOTE | agent: Vik Demoworth | caller: Milo Draftwell | 07/02/2026\n- Policy number HO-7254138.\n- Insured Milo Draftwell reporting the loss.\n- Loss occurred on 06/29/2026.\n- Location of loss: 3726 Demo Drive, Fixture City, AZ 00012.\n- Caller reports damp coming through the foundation walls.\n- No injuries.\n- Caller estimates damage at about $89,000.\n- Best callback number (602) 555-0190.",
  "gold_fields": {
    "policy_number": "HO-7254138",
    "insured_name": "Milo Draftwell",
    "date_of_loss": "2026-06-29",
    "time_of_loss": "UNKNOWN",
    "loss_location": "3726 Demo Drive, Fixture City, AZ 00012",
    "loss_description": "damp coming through the foundation walls",
    "police_report_number": "UNKNOWN",
    "injuries": "no",
    "estimated_amount": "89000.00",
    "contact_phone": "(602) 555-0190",
    "page_ref": "UNKNOWN"
  },
  "gold_code": "PRL-FLD-04",
  "gold_flags": [],
  "before": {
    "extracted": {
      "policy_number": "HO-7254138",
      "insured_name": "Milo Draftwell",
      "date_of_loss": "2026-06-29",
      "time_of_loss": "UNKNOWN",
      "loss_location": "3726 Demo Drive, Fixture City, AZ 00012",
      "loss_description": "damp coming through the foundation walls.",
      "police_report_number": "UNKNOWN",
      "injuries": "no",
      "estimated_amount": "89000.00",
      "contact_phone": "(602) 555-0190",
      "page_ref": "UNKNOWN"
    },
    "code": "PRL-FLD-04",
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
          "start": 87,
          "end": 97,
          "quote": "HO-7254138",
          "page": "UNKNOWN"
        },
        "insured_name": {
          "start": 43,
          "end": 57,
          "quote": "Milo Draftwell",
          "page": "UNKNOWN"
        },
        "loss_location": {
          "start": 195,
          "end": 234,
          "quote": "3726 Demo Drive, Fixture City, AZ 00012",
          "page": "UNKNOWN"
        },
        "loss_description": {
          "start": 253,
          "end": 294,
          "quote": "damp coming through the foundation walls.",
          "page": "UNKNOWN"
        },
        "contact_phone": {
          "start": 377,
          "end": 391,
          "quote": "(602) 555-0190",
          "page": "UNKNOWN"
        },
        "date_of_loss": {
          "start": 163,
          "end": 173,
          "quote": "06/29/2026",
          "page": "UNKNOWN"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "PRL-FLD-04",
      "stp": true,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "policy_number": "HO-7254138",
      "insured_name": "Milo Draftwell",
      "date_of_loss": "2026-06-29",
      "time_of_loss": "UNKNOWN",
      "loss_location": "3726 Demo Drive, Fixture City, AZ 00012",
      "loss_description": "damp coming through the foundation walls",
      "police_report_number": "UNKNOWN",
      "injuries": "no",
      "estimated_amount": "89000.00",
      "contact_phone": "(602) 555-0190",
      "page_ref": "UNKNOWN"
    },
    "code": "PRL-FLD-04",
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
          "start": 87,
          "end": 97,
          "quote": "HO-7254138",
          "page": "UNKNOWN"
        },
        "insured_name": {
          "start": 43,
          "end": 57,
          "quote": "Milo Draftwell",
          "page": "UNKNOWN"
        },
        "loss_location": {
          "start": 195,
          "end": 234,
          "quote": "3726 Demo Drive, Fixture City, AZ 00012",
          "page": "UNKNOWN"
        },
        "loss_description": {
          "start": 253,
          "end": 293,
          "quote": "damp coming through the foundation walls",
          "page": "UNKNOWN"
        },
        "contact_phone": {
          "start": 377,
          "end": 391,
          "quote": "(602) 555-0190",
          "page": "UNKNOWN"
        },
        "date_of_loss": {
          "start": 163,
          "end": 173,
          "quote": "06/29/2026",
          "page": "UNKNOWN"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "PRL-FLD-04",
      "stp": true,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

### b-extract-test-0019

```json
{
  "id": "b-extract-test-0019",
  "split": "test",
  "case_sha256": "4fb0d505dea7385257e235e734d8b4119b8389f140da6d1b4faf9a416dacea39",
  "input": "From: dee39@example.net\nTo: submissions@example.com\nDate: 05/16/2026\nSubject: Submission - Specimen Bakery Co. - Cyber\n\n[page 1]\nHi team,\n\nPlease find attached our submission for Specimen Bakery Co., Cyber.\nLine of business: Cyber\nAnnual revenue: $14,600,000.00; about 44,000 customer records held.\nProposed effective date: 07/05/2026\nRequesting limits of $1,000,000.00 per claim / $1,000,000.00 aggregate.\nLargest single loss: 2023-2024 fraudulent funds transfer after phishing, $94,090.03 paid.\n\nThanks,\nDee Mockford\nSamplefield & Co Insurance Brokers\n(614) 555-0133\n\n[page 2]\nSCHEDULE OF LOCATIONS\nLoc | Address                                        | Occupancy     | Employees\n----+------------------------------------------------+---------------+----------\n1   | 3591 Placeholder Avenue, Exampleport, WA 00031 | Manufacturing | 28       \n2   | 2610 Placeholder Avenue, Exampleport, WA 00071 | Manufacturing | 19       \n3   | 9118 Dummy Terrace, Stubbsville, GA 00067      | Manufacturing | 26       \n\n[page 3]\nLOSS RUN (5 years, valued 04/19/2026)\nPolicy year | Claims | Paid       | Reserved \n------------+--------+------------+----------\n2021-2022   | 1      | $980.81    | $0.00    \n2022-2023   | 1      | $1,314.86  | $2,426.89\n2023-2024   | 1      | $94,090.03 | $0.00    \n2024-2025   | 1      | $10,059.73 | $0.00    \n2025-2026   | 1      | $9,709.05  | $5,976.98",
  "gold_fields": {
    "insured_name": "Specimen Bakery Co.",
    "broker_name": "Samplefield & Co Insurance Brokers",
    "effective_date": "2026-07-05",
    "line_of_business": "Cyber",
    "total_insured_value": "UNKNOWN",
    "number_of_locations": "3",
    "loss_years_reported": "5",
    "total_paid_losses": "116154.48",
    "largest_single_loss": "94090.03",
    "requested_limit": "1000000.00"
  },
  "gold_code": "LOB-CY",
  "gold_flags": [],
  "before": {
    "extracted": {
      "insured_name": "Specimen Bakery Co.",
      "broker_name": "Samplefield & Co Insurance Brokers",
      "effective_date": "2026-07-05",
      "line_of_business": "Cyber",
      "total_insured_value": "UNKNOWN",
      "number_of_locations": "3",
      "loss_years_reported": "5",
      "total_paid_losses": "116154.48",
      "largest_single_loss": "94090.03",
      "requested_limit": "1000000.00"
    },
    "code": "LOB-CY",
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
          "start": 91,
          "end": 110,
          "quote": "Specimen Bakery Co.",
          "page": "UNKNOWN"
        },
        "broker_name": {
          "start": 519,
          "end": 553,
          "quote": "Samplefield & Co Insurance Brokers",
          "page": "p1"
        },
        "line_of_business": {
          "start": 113,
          "end": 118,
          "quote": "Cyber",
          "page": "UNKNOWN"
        },
        "effective_date": {
          "start": 324,
          "end": 334,
          "quote": "07/05/2026",
          "page": "p1"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "LOB-CY",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
      "appetite_advisory": {
        "recommendation": "request_information",
        "reason_codes": [
          "INCONSISTENT_INFORMATION"
        ]
      }
    },
    "appetite_output": "{\n  \"recommendation\": \"request_information\",\n  \"reason_codes\": [\n    \"INCONSISTENT_INFORMATION\"\n  ]\n}",
    "appetite_evaluation": {
      "valid": true,
      "correct": false,
      "recommendation_correct": false,
      "prediction": {
        "recommendation": "request_information",
        "reason_codes": [
          "INCONSISTENT_INFORMATION"
        ]
      },
      "gold": {
        "recommendation": "refer",
        "reason_codes": [
          "SPECIALIST_LINE"
        ]
      },
      "errors": []
    }
  },
  "after": {
    "extracted": {
      "insured_name": "Specimen Bakery Co.",
      "broker_name": "Samplefield & Co Insurance Brokers",
      "effective_date": "2026-07-05",
      "line_of_business": "Cyber",
      "total_insured_value": "UNKNOWN",
      "number_of_locations": "3",
      "loss_years_reported": "5",
      "total_paid_losses": "116154.48",
      "largest_single_loss": "94090.03",
      "requested_limit": "1000000.00"
    },
    "code": "LOB-CY",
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
          "start": 91,
          "end": 110,
          "quote": "Specimen Bakery Co.",
          "page": "UNKNOWN"
        },
        "broker_name": {
          "start": 519,
          "end": 553,
          "quote": "Samplefield & Co Insurance Brokers",
          "page": "p1"
        },
        "line_of_business": {
          "start": 113,
          "end": 118,
          "quote": "Cyber",
          "page": "UNKNOWN"
        },
        "effective_date": {
          "start": 324,
          "end": 334,
          "quote": "07/05/2026",
          "page": "p1"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "LOB-CY",
      "stp": false,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
      "appetite_advisory": {
        "recommendation": "refer",
        "reason_codes": [
          "SPECIALIST_LINE"
        ]
      }
    },
    "appetite_output": "{\n  \"recommendation\": \"refer\",\n  \"reason_codes\": [\n    \"SPECIALIST_LINE\"\n  ]\n}",
    "appetite_evaluation": {
      "valid": true,
      "correct": true,
      "recommendation_correct": true,
      "prediction": {
        "recommendation": "refer",
        "reason_codes": [
          "SPECIALIST_LINE"
        ]
      },
      "gold": {
        "recommendation": "refer",
        "reason_codes": [
          "SPECIALIST_LINE"
        ]
      },
      "errors": []
    }
  }
}
```

### b-extract-test-0044

```json
{
  "id": "b-extract-test-0044",
  "split": "test",
  "case_sha256": "5c5ad0b2578cd5d481c2f3ddf2035bf49b87b9619822e06fe44af045fe4640bf",
  "input": "From: arlo.notreal@example.com\nTo: claims@example.com\nDate: 2026-06-17\nSubject: New claim - Renters\n\n[page 1]\nInsured: Arlo Notreal.\nPolicy number HO-6515034.\nLoss occurred on 2026-06-15.\n\n[page 2]\nClaim reference from an earlier letter: HO-2738455 (not the policy number).\nWhat happened: a wildfire burning through the subdivision.\n\n[page 3]\nI estimate the damage at about $18,000.\nLocation of loss: 4875 Fixture Way, Exampleport, WA 00033.\nMy agent's desk line is (206) 555-0100.\nPrior claim on 2025-06-15 for a different loss, closed.\nBest callback number (206) 555-0159.\nTime of loss approx. 10:45am.\nNobody was hurt.",
  "gold_fields": {
    "policy_number": "HO-6515034",
    "insured_name": "Arlo Notreal",
    "date_of_loss": "2026-06-15",
    "time_of_loss": "10:45",
    "loss_location": "4875 Fixture Way, Exampleport, WA 00033",
    "loss_description": "a wildfire burning through the subdivision",
    "police_report_number": "UNKNOWN",
    "injuries": "no",
    "estimated_amount": "18000.00",
    "contact_phone": "(206) 555-0159",
    "page_ref": "p1"
  },
  "gold_code": "PRL-FIR-03",
  "gold_flags": [],
  "before": {
    "extracted": {
      "policy_number": "HO-6515034",
      "insured_name": "Arlo Notreal.",
      "date_of_loss": "2026-06-15",
      "time_of_loss": "10:45",
      "loss_location": "4875 Fixture Way, Exampleport, WA 00033.",
      "loss_description": "a wildfire burning through the subdivision.",
      "police_report_number": "UNKNOWN",
      "injuries": "no",
      "estimated_amount": "18000.00",
      "contact_phone": "(206) 555-0159",
      "page_ref": "p1"
    },
    "code": "PRL-FIR-03",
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
          "start": 147,
          "end": 157,
          "quote": "HO-6515034",
          "page": "p1"
        },
        "insured_name": {
          "start": 119,
          "end": 132,
          "quote": "Arlo Notreal.",
          "page": "p1"
        },
        "loss_location": {
          "start": 401,
          "end": 441,
          "quote": "4875 Fixture Way, Exampleport, WA 00033.",
          "page": "p3"
        },
        "loss_description": {
          "start": 289,
          "end": 332,
          "quote": "a wildfire burning through the subdivision.",
          "page": "p2"
        },
        "contact_phone": {
          "start": 559,
          "end": 573,
          "quote": "(206) 555-0159",
          "page": "p3"
        },
        "date_of_loss": {
          "start": 176,
          "end": 186,
          "quote": "2026-06-15",
          "page": "p1"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "PRL-FIR-03",
      "stp": true,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  },
  "after": {
    "extracted": {
      "policy_number": "HO-6515034",
      "insured_name": "Arlo Notreal",
      "date_of_loss": "2026-06-15",
      "time_of_loss": "10:45",
      "loss_location": "4875 Fixture Way, Exampleport, WA 00033",
      "loss_description": "a wildfire burning through the subdivision",
      "police_report_number": "UNKNOWN",
      "injuries": "no",
      "estimated_amount": "18000.00",
      "contact_phone": "(206) 555-0159",
      "page_ref": "p1"
    },
    "code": "PRL-FIR-03",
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
          "start": 147,
          "end": 157,
          "quote": "HO-6515034",
          "page": "p1"
        },
        "insured_name": {
          "start": 119,
          "end": 131,
          "quote": "Arlo Notreal",
          "page": "p1"
        },
        "loss_location": {
          "start": 401,
          "end": 440,
          "quote": "4875 Fixture Way, Exampleport, WA 00033",
          "page": "p3"
        },
        "loss_description": {
          "start": 289,
          "end": 331,
          "quote": "a wildfire burning through the subdivision",
          "page": "p2"
        },
        "contact_phone": {
          "start": 559,
          "end": 573,
          "quote": "(206) 555-0159",
          "page": "p3"
        },
        "date_of_loss": {
          "start": 176,
          "end": 186,
          "quote": "2026-06-15",
          "page": "p1"
        }
      },
      "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
      "proposed_code": "PRL-FIR-03",
      "stp": true,
      "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision"
    },
    "appetite_output": null,
    "appetite_evaluation": null
  }
}
```

## Other repeat outcomes

Available: 134. Showing at most 2; unavailable examples are not invented.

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
  }
}
```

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
  }
}
```

## Sources

- [Scored manifest](../base-repeat/manifest.json)
- [Per-case snapshots](../base-repeat/cases.jsonl)
- [Frozen data provenance](../../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../../docs/labs/lab03d.md)
- [Dated price evidence](../../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
