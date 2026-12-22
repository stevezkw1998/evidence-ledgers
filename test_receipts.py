import unittest
from receipts import completion_gate, encoded_size, packet, verify

REQ = [{"kind": "order", "entity": "1", "equals": {"status": "cancelled"}}]
def event(seq, state, entity="1"):
    return {"seq": seq, "kind": "order", "entity": entity, "state": state, "source": str(seq)}


class ReceiptTests(unittest.TestCase):
    def test_success_requires_correct_identity(self):
        self.assertEqual(verify(REQ, [event(0, {"status":"cancelled"})])["verdict"], "success")
        self.assertEqual(verify(REQ, [event(0, {"status":"cancelled"}, "2")])["verdict"], "unknown")

    def test_missing_vs_failure(self):
        self.assertEqual(verify(REQ, [])["verdict"], "unknown")
        self.assertEqual(verify(REQ, [event(0, {"status":"pending"})])["verdict"], "failure")
        self.assertEqual(verify(REQ, [event(0, {})])["verdict"], "unknown")

    def test_invalidation(self):
        es = [event(0, {"status":"cancelled"}), event(1, None)]
        self.assertEqual(verify(REQ, es)["verdict"], "unknown")

    def test_newest_omission_cannot_resurrect_old_evidence(self):
        es = [event(0, {"status":"cancelled"}), event(1, {"status":"pending", "extra":"x"*500})]
        p = packet(es, REQ, 128)
        self.assertEqual(p, [])
        self.assertEqual(verify(REQ, p)["verdict"], "unknown")

    def test_source_and_budget(self):
        es = [event(0, {"status":"cancelled"}), event(1, {"status":"pending"}, "2")]
        p = packet(es, REQ, 100)
        self.assertLessEqual(encoded_size(p), 100)
        self.assertEqual(verify(REQ, p)["evidence"], [0])

    def test_strict_order(self):
        with self.assertRaises(ValueError):
            verify(REQ, [event(0, {}), event(0, {})])

    def test_scope(self):
        es = [event(0, {"status":"cancelled"})]
        self.assertEqual(completion_gate(REQ, es, [])["verdict"], "success")
        self.assertEqual(completion_gate(REQ, es)["verdict"], "unknown")
        self.assertEqual(completion_gate(REQ, es, ["unexpected"])["verdict"], "unknown")

    def test_multi_requirement(self):
        reqs = REQ + [{"kind":"order","entity":"2","equals":{"status":"cancelled"}}]
        self.assertEqual(verify(reqs,[event(0,{"status":"cancelled"})])["verdict"], "unknown")
        self.assertEqual(verify(reqs,[event(0,{"status":"cancelled"}),event(1,{"status":"pending"},"2")])["verdict"], "failure")

if __name__ == "__main__":
    unittest.main()

class NestedReceiptTests(unittest.TestCase):
    def test_partial_nested_snapshot(self):
        req = [{"kind": "order", "entity": "1", "equals": {"address": {"city":"SJ","zip":"95112"}}}]
        self.assertEqual(verify(req,[event(0,{"address":{"city":"SJ"}})])["verdict"],"unknown")
        self.assertEqual(verify(req,[event(0,{"address":{"city":"LA"}})])["verdict"],"failure")
        self.assertEqual(verify(req,[event(0,{"address":{"city":"SJ","zip":"95112"}})])["verdict"],"success")
