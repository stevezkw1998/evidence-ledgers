"""Inspect AI adapter for trusted recorder metadata, not model-supplied text."""
from inspect_ai.scorer import Score, mean, scorer
from receipts import completion_gate, verify


@scorer(metrics={"verified_success": [mean()], "resolved": [mean()]})
def evidence_receipt_scorer(require_scope=False):
    async def score(state, target):
        # The application must populate this metadata from a trusted recorder.
        # Do not let the evaluated model write to it.
        record = (state.metadata or {}).get("evidence_receipt")
        if record is None:
            result = {"verdict": "unknown", "evidence": [], "reason": "no_recorder_metadata"}
        else:
            result = (completion_gate(record["requirements"], record["events"],
                                      record.get("unexpected_write_ids"))
                      if require_scope else verify(record["requirements"], record["events"]))
        verdict = result["verdict"]
        return Score(value={"verified_success": int(verdict == "success"),
                            "resolved": int(verdict != "unknown")},
                     answer=verdict, metadata=result)
    return score
