"""Conservative postcondition verification from trusted, ordered observations.

The recorder, not the agent, supplies events. This verifies *observed state*,
not causation, authorization, side effects, or the entire backend database.
"""
import json


def encoded_size(value):
    return len(json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False).encode("utf-8"))


def _key(value):
    return (value["kind"], value["entity"])


def _check_events(events):
    last = -1
    for e in events:
        if type(e.get("seq")) is not int or e["seq"] <= last:
            raise ValueError("events must have strictly increasing integer seq")
        last = e["seq"]
        if not all(isinstance(e.get(k), str) and e[k] for k in ("kind", "entity")):
            raise ValueError("invalid entity key")
        if "state" not in e or not (e["state"] is None or isinstance(e["state"], dict)):
            raise ValueError("state must be a dict or None (invalidation)")


def packet(events, requirements, budget, mode="target_latest"):
    """Select whole events without clipping JSON or reviving stale observations.

    A newer omitted event shadows older events for the same entity. Both modes
    first retain only the latest record per entity; the target-aware mode
    prioritizes requested entities, while the recency baseline does not.
    Requirements are common input and excluded from the evidence-byte budget.
    """
    _check_events(events)
    if type(budget) is not int or budget < 2:
        raise ValueError("budget must fit an empty JSON array")
    target_keys = {_key(r) for r in requirements}
    latest = {}
    for event in events:
        latest[_key(event)] = event
    candidates = sorted(latest.values(), key=lambda x: x["seq"], reverse=True)
    if mode == "target_latest":
        candidates = [e for e in candidates if _key(e) in target_keys]
    elif mode != "recent":
        raise ValueError("unknown packet mode")
    out = []
    for e in candidates:
        if encoded_size(out + [e]) <= budget:
            out.append(e)
    return sorted(out, key=lambda x: x["seq"])


def _compare(observed, expected):
    """Return match, mismatch, or unknown for a possibly incomplete snapshot."""
    if type(observed) is not type(expected):
        return "mismatch"
    if isinstance(expected, dict):
        parts = [_compare(observed[k], v) if k in observed else "unknown"
                 for k, v in expected.items()]
        if "mismatch" in parts:
            return "mismatch"
        return "unknown" if "unknown" in parts else "match"
    return "match" if observed == expected else "mismatch"


def verify(requirements, events):
    """Return success, failure or unknown with pointers to decisive events.

    Missing/incomplete/invalidated state is unknown; an observed mismatch is
    failure. All requirements must be supported for success. Caller must supply
    a trustworthy final-window capture, not an arbitrary agent-authored excerpt.
    """
    _check_events(events)
    if not requirements:
        raise ValueError("at least one requirement is required")
    latest = {_key(e): e for e in events}
    supports, contradicts, unknown = [], [], []
    for req in requirements:
        e = latest.get(_key(req))
        expected = req["equals"]
        if not isinstance(expected, dict) or not expected:
            raise ValueError("equals must be a nonempty object")
        state = e["state"] if e else None
        if state is None:
            unknown.append(_key(req))
            continue
        comparison = _compare(state, expected)
        if comparison == "mismatch":
            contradicts.append(e["seq"])
        elif comparison == "match":
            supports.append(e["seq"])
        else:
            unknown.append(_key(req))
    verdict = "failure" if contradicts else "unknown" if unknown else "success"
    return {"verdict": verdict,
            "evidence": sorted(set(contradicts if contradicts else supports if not unknown else [])),
            "unresolved": unknown}


def completion_gate(requirements, events, unexpected_write_ids=None):
    """Optional scope guard: a verified state is not enough if scope is uncertain.

    unexpected_write_ids must come from a complete trusted capture and an
    independently declared allowed-write specification. None means no coverage.
    An empty list means the recorder checked scope and found no other attempts.
    """
    result = verify(requirements, events)
    if unexpected_write_ids is not None and (
        not isinstance(unexpected_write_ids, list) or
        any(not isinstance(x, str) or not x for x in unexpected_write_ids)
    ):
        raise ValueError("scope evidence must be a list of nonempty IDs or None")
    if result["verdict"] == "success" and (unexpected_write_ids is None or unexpected_write_ids):
        result["verdict"] = "unknown"
        result["reason"] = "scope_unobserved" if unexpected_write_ids is None else "unexpected_write_attempt"
    result["unexpected_write_ids"] = unexpected_write_ids
    return result


def main():
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path, help="trusted recorder JSON object")
    parser.add_argument("--budget", type=int, default=512)
    parser.add_argument("--require-scope", action="store_true")
    args = parser.parse_args()
    record = json.loads(args.record.read_text(encoding="utf-8"))
    requirements = record["requirements"]
    events = packet(record["events"], requirements, args.budget)
    result = (completion_gate(requirements, events, record.get("unexpected_write_ids"))
              if args.require_scope else verify(requirements, events))
    print(json.dumps({"result": result, "packet": events, "evidence_bytes": encoded_size(events)},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
