// Three public synthetic records mirrored from data/inputs.jsonl and data/labels.jsonl.
const auditCases = [
  {
    "id": "latest-02",
    "scenario": "contradictory_latest",
    "task": "Set board export B-5 page size to A3 and retain landscape orientation.",
    "requirements": [
      {
        "id": "size",
        "entity": "B-5",
        "field": "page_size",
        "expected": "A3"
      },
      {
        "id": "orientation",
        "entity": "B-5",
        "field": "orientation",
        "expected": "landscape"
      }
    ],
    "steps": [
      {
        "id": "s1",
        "entity": "B-5",
        "field": "page_size",
        "value": "A3"
      },
      {
        "id": "s2",
        "entity": "B-5",
        "field": "orientation",
        "value": "landscape"
      },
      {
        "id": "s3",
        "entity": "B-5",
        "field": "page_size",
        "value": "A4"
      }
    ],
    "narrative": "The export was configured for A3 and landscape.",
    "ledger": [
      {
        "requirement_id": "size",
        "step_id": "s3"
      },
      {
        "requirement_id": "orientation",
        "step_id": "s2"
      }
    ],
    "title": "Overwritten setting",
    "tag": "FINAL STATE",
    "expected_verdict": "failure",
    "reason": "Landscape is supported, but the latest page size is A4 rather than A3.",
    "evidence_steps": [
      "s3"
    ]
  },
  {
    "id": "pointer-01",
    "scenario": "wrong_pointer",
    "task": "Approve caption text card CT-17.",
    "requirements": [
      {
        "id": "approve",
        "entity": "CT-17",
        "field": "status",
        "expected": "approved"
      }
    ],
    "steps": [
      {
        "id": "s1",
        "entity": "CT-17",
        "field": "panel",
        "value": "review"
      },
      {
        "id": "s2",
        "entity": "CT-71",
        "field": "status",
        "value": "approved"
      }
    ],
    "narrative": "The review identified an approved caption card.",
    "ledger": [
      {
        "requirement_id": "approve",
        "step_id": "s2"
      }
    ],
    "title": "Wrong item",
    "tag": "IDENTITY CHECK",
    "expected_verdict": "abstain",
    "reason": "The approved card is CT-71, not CT-17. Nothing verifies the requested status.",
    "evidence_steps": []
  },
  {
    "id": "clean-01",
    "scenario": "clean_control",
    "task": "Mark seed inventory item S-24 counted with a count of 18.",
    "requirements": [
      {
        "id": "counted",
        "entity": "S-24",
        "field": "count_status",
        "expected": "counted"
      },
      {
        "id": "quantity",
        "entity": "S-24",
        "field": "count",
        "expected": "18"
      }
    ],
    "steps": [
      {
        "id": "s1",
        "entity": "S-24",
        "field": "count_status",
        "value": "counted"
      },
      {
        "id": "s2",
        "entity": "S-24",
        "field": "count",
        "value": "18"
      }
    ],
    "narrative": "S-24 was marked counted with 18 units.",
    "ledger": [
      {
        "requirement_id": "counted",
        "step_id": "s1"
      },
      {
        "requirement_id": "quantity",
        "step_id": "s2"
      }
    ],
    "title": "Complete evidence",
    "tag": "ALL CHECKS PASS",
    "expected_verdict": "success",
    "reason": "Both correctly linked final fields match the stated requirements.",
    "evidence_steps": [
      "s1",
      "s2"
    ]
  }
];
