import unittest

import replay


def arm(cs=0, cf=0, fs=0, ff=0, answers=0, errors=0):
    return {"correct_success": cs, "correct_failure": cf,
            "false_success": fs, "false_failure": ff,
            "direct_answers": answers, "direct_errors": errors}


class ReplayTests(unittest.TestCase):
    def test_rates_use_outcome_denominators(self):
        got = replay.metrics(arm(3, 2, 1, 2, 5, 1), 5, 3)
        self.assertEqual(got["answered"], 8)
        self.assertEqual(got["correct"], 5)
        self.assertEqual(got["fs_rate"], 1 / 3)
        self.assertEqual(got["ff_rate"], 2 / 5)
        self.assertEqual(got["accuracy"], 5 / 8)
        self.assertEqual(got["risk"], 3 / 8)

    def test_empty_arm_has_abstention_and_undefined_rates(self):
        got = replay.metrics(arm(), 4, 5)
        self.assertEqual(got["answered"], 0)
        self.assertEqual(got["correct"], 0)
        self.assertEqual(got["abstained"], 9)
        self.assertEqual(got["coverage"], 0)
        for key in ("accuracy", "risk"):
            self.assertIsNone(got[key])

    def test_inconsistent_inputs_raise(self):
        with self.assertRaises(ValueError):
            replay.metrics(arm(fs=-1), 0, 0)
        with self.assertRaises(ValueError):
            replay.metrics({"correct_success": 1}, 1, 0)
        with self.assertRaises(ValueError):
            replay.metrics(arm(2), 1, 0)
        with self.assertRaises(ValueError):
            replay.metrics(arm(answers=1, errors=2), 4, 5)

    def test_matched_fs_is_signed_and_uses_reference_failures(self):
        ledger = replay.metrics(arm(4, 1, 3, 0), 4, 5)
        narrative = replay.metrics(arm(3, 0, 1, 0), 4, 5)
        self.assertAlmostEqual(replay.matched_fs(ledger, narrative, 5), 0.1)
        self.assertAlmostEqual(replay.matched_fs(narrative, ledger, 5), -0.1)

    def test_matched_fs_undefined_when_uncovered(self):
        empty = replay.metrics(arm(), 0, 0)
        full = replay.metrics(arm(1), 1, 0)
        self.assertIsNone(replay.matched_fs(empty, full, 1))
        self.assertIsNone(replay.matched_fs(full, empty, 1))


if __name__ == "__main__":
    unittest.main()
