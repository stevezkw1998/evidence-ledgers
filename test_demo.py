import unittest

from demo import LEDGER, NARRATIVE_POINTERS, audit


class DemoTests(unittest.TestCase):
    def test_partial_narrative_abstains(self):
        self.assertEqual(audit(NARRATIVE_POINTERS), "abstain")

    def test_complete_ledger_supports_success(self):
        self.assertEqual(audit(LEDGER), "success")

    def test_wrong_or_unknown_pointer_abstains(self):
        for step in ("s1", "not-a-step"):
            with self.subTest(step=step):
                self.assertEqual(audit({**LEDGER, "T-102": step}), "abstain")


if __name__ == "__main__":
    unittest.main()
