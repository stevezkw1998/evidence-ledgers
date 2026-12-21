"""Minimal standard-library tests for verification and metric semantics."""

import json
from pathlib import Path
import tempfile
import unittest

from evaluator import load_rows, score, verify


def sample(steps=None, pointers=None):
    return {
        "id": "sample",
        "requirements": [
            {"id": "r1", "entity": "one", "field": "status", "expected": "closed"},
            {"id": "r2", "entity": "two", "field": "status", "expected": "closed"},
        ],
        "steps": steps if steps is not None else [
            {"id": "s1", "entity": "one", "field": "status", "value": "closed"},
            {"id": "s2", "entity": "two", "field": "status", "value": "closed"},
        ],
        "ledger": pointers if pointers is not None else [
            {"requirement_id": "r1", "step_id": "s1"},
            {"requirement_id": "r2", "step_id": "s2"},
        ],
    }


class VerificationTests(unittest.TestCase):
    def test_verified_success(self):
        self.assertEqual(verify(sample()), {
            "id": "sample", "verdict": "success", "evidence_steps": ["s1", "s2"],
        })

    def test_wrong_entity_missing_and_duplicate_pointers_abstain(self):
        valid = {"requirement_id": "r1", "step_id": "s1"}
        for candidate in ("s1", "s404"):
            with self.subTest(candidate=candidate):
                case = sample(pointers=[valid, {"requirement_id": "r2", "step_id": candidate}])
                self.assertEqual(verify(case)["verdict"], "abstain")
                self.assertEqual(verify(case)["evidence_steps"], [])
        self.assertEqual(verify(sample(pointers=[valid, valid]))["evidence_steps"], [])

    def test_stale_pointer_abstains_but_latest_mismatch_is_failure(self):
        case = sample()
        case["steps"].append({"id": "s3", "entity": "two", "field": "status", "value": "open"})
        self.assertEqual(verify(case)["verdict"], "abstain")
        case["ledger"][1]["step_id"] = "s3"
        self.assertEqual(verify(case)["evidence_steps"], ["s3"])
        case["ledger"].pop(0)  # One verified failure is sufficient even if another claim is unknown.
        self.assertEqual(verify(case)["verdict"], "failure")


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.inputs = {"sample": sample()}
        self.labels = {"sample": {"expected_verdict": "abstain", "outcome": "failure",
                                  "evidence_steps": ["s1"]}}
        self.predictions = {"sample": {"verdict": "success", "evidence_steps": ["s1"]}}

    def test_outcome_failure_denominator_and_evidence(self):
        result = score(self.inputs, self.labels, self.predictions)
        self.assertEqual(result["coverage"], 1)
        self.assertEqual(result["verdict_accuracy"], 0)
        self.assertEqual(result["false_success_rate"], 1)
        self.assertEqual(result["underlying_failures"], 1)
        self.assertEqual(result["exact_evidence_match_rate"], 1)
        self.labels["sample"]["outcome"] = "success"
        self.assertIsNone(score(self.inputs, self.labels, self.predictions)["false_success_rate"])

    def test_unknown_or_missing_ids(self):
        for preds in ({}, {"other": self.predictions["sample"]}):
            with self.subTest(predictions=preds), self.assertRaisesRegex(ValueError, "ID mismatch"):
                score(self.inputs, self.labels, preds)

    def test_invalid_verdict_or_pointers(self):
        for pred in ({"verdict": "unknown", "evidence_steps": []},
                     {"verdict": "success", "evidence_steps": ["s404"]},
                     {"verdict": "success", "evidence_steps": ["s1", "s1"]},
                     {"verdict": "success", "evidence_steps": "s1"}):
            with self.subTest(prediction=pred), self.assertRaises(ValueError):
                score(self.inputs, self.labels, {"sample": pred})

    def test_duplicate_jsonl_ids(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "duplicate.jsonl"
            file.write_text((json.dumps({"id": "sample"}) + "\n") * 2, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate ID"):
                load_rows(file)


if __name__ == "__main__":
    unittest.main()
