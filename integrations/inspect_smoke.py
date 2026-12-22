"""Local offline Inspect AI integration test. Run: python -m integrations.inspect_smoke"""
import tempfile
from inspect_ai import Task, eval
from inspect_ai.dataset import Sample
from inspect_ai.solver import solver
from integrations.inspect_scorer import evidence_receipt_scorer


@solver
def replay():
    async def solve(state, generate):
        return state
    return solve


def main():
    req = [{"kind": "order", "entity": "example", "equals":{"status":"cancelled"}}]
    event = {"seq": 0, "kind": "order", "entity": "example",
             "state": {"status":"cancelled"}, "source":"example-tool-result"}
    samples = [
        Sample(id="confirmed",input="Synthetic replay",metadata={"evidence_receipt":
               {"requirements":req,"events":[event],"unexpected_write_ids":[]}}),
        Sample(id="no-receipt",input="Synthetic replay"),
        Sample(id="extra-write",input="Synthetic replay",metadata={"evidence_receipt":
               {"requirements":req,"events":[event],"unexpected_write_ids":["other-call"]}}),
    ]
    with tempfile.TemporaryDirectory() as log_dir:
        logs = eval(Task(dataset=samples, solver=replay(),
                         scorer=evidence_receipt_scorer(require_scope=True)),
                    model="mockllm/model", log_dir=log_dir, display="none")
        assert logs[0].status == "success", logs[0].error
        got = {s.id: next(iter(s.scores.values())).answer for s in logs[0].samples}
        assert got == {"confirmed":"success","no-receipt":"unknown","extra-write":"unknown"}, got
        print("Inspect AI offline smoke test passed:", got)


if __name__ == "__main__":
    main()
