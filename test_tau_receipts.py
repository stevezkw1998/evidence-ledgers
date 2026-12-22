import unittest
from benchmarks.receipts.tau_retail import events_from_messages, unexpected_writes
from receipts import verify

REQ = [{"kind":"order","entity":"A","equals":{"status":"cancelled"}}]
def call(id, name="cancel_pending_order", order="A"):
    return {"role":"assistant","tool_calls":[{"id":id,"name":name,"arguments":{"order_id":order}}]}
def response(id, content='{"order_id":"A","status":"cancelled"}', error=False):
    return {"role":"tool","id":id,"content":content,"error":error}


class ReplayTests(unittest.TestCase):
    def test_call_without_response(self):
        self.assertEqual(verify(REQ,events_from_messages([call("x")]))["verdict"],"unknown")

    def test_wrong_entity(self):
        self.assertEqual(verify(REQ,events_from_messages([call("x"),response("x",'{"order_id":"B","status":"cancelled"}')]))["verdict"],"unknown")

    def test_unpaired_tool_response(self):
        self.assertEqual(verify(REQ,events_from_messages([response("x")]))["verdict"],"unknown")

    def test_later_failed_write_invalidates(self):
        es=events_from_messages([call("x"),response("x"),call("y"),response("y",error=True)])
        self.assertEqual(verify(REQ,es)["verdict"],"unknown")

    def test_matching_readback_refreshes(self):
        es=events_from_messages([call("x"),response("x",error=True),
            call("y","get_order_details"),response("y")])
        self.assertEqual(verify(REQ,es)["verdict"],"success")

    def test_scope_detects_wrong_target(self):
        msg=[call("x"),call("y",order="B")]
        self.assertEqual(unexpected_writes(msg,msg[0]["tool_calls"][0]),["y"])

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            events_from_messages([call("x"),call("x")])
