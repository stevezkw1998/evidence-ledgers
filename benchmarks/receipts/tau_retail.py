"""Offline replay of publicly released tau-bench retail traces (no model/API).
Targets are fixed by reference actions; evaluation labels are read only after
prediction. The whole-DB label is stricter than the tested postcondition.
"""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from receipts import completion_gate, encoded_size, packet, verify

WRITES = {"return_delivered_order_items", "modify_pending_order_items",
          "exchange_delivered_order_items", "cancel_pending_order",
          "modify_pending_order_address", "modify_user_address",
          "modify_pending_order_payment"}
SUPPORTED = {"cancel_pending_order", "modify_pending_order_address", "modify_user_address"}
AIRLINE_WRITES = {"book_reservation", "cancel_reservation", "send_certificate",
                  "update_reservation_baggages", "update_reservation_flights",
                  "update_reservation_passengers"}
AIRLINE_SUPPORTED = {"cancel_reservation", "update_reservation_baggages"}
ADDRESS = ("address1", "address2", "city", "state", "country", "zip")
BUDGETS = (128, 256, 512, 1024)
SOURCE_FILES = ("claude-3-7-sonnet-20250219_retail_default_gpt-4.1-2025-04-14_4trials.json",
                "gpt-4.1-2025-04-14_retail_default_gpt-4.1-2025-04-14_4trials.json",
                "gpt-4.1-mini-2025-04-14_retail_base_gpt-4.1-2025-04-14_4trials.json",
                "o4-mini-2025-04-16_retail_default_gpt-4.1-2025-04-14_4trials.json")


def target(task, domain="retail"):
    writes, supported = (WRITES, SUPPORTED) if domain == "retail" else (AIRLINE_WRITES, AIRLINE_SUPPORTED)
    actions = [a for a in task["evaluation_criteria"].get("actions") or [] if a["name"] in writes]
    if len(actions) != 1 or actions[0]["name"] not in supported:
        return None
    a = actions[0]
    args = a["arguments"]
    if domain == "airline":
        equals = ({"status": "cancelled"} if a["name"] == "cancel_reservation"
                  else {k: args[k] for k in ("total_baggages", "nonfree_baggages")})
        return [{"kind":"reservation","entity":args["reservation_id"],"equals":equals}], a
    kind = "user" if a["name"] == "modify_user_address" else "order"
    equals = ({"status": "cancelled", "cancel_reason": args["reason"]}
              if a["name"] == "cancel_pending_order"
              else {"address": {k: args[k] for k in ADDRESS}})
    return [{"kind": kind, "entity": args[kind + "_id"], "equals": equals}], a


def events_from_messages(messages, domain="retail"):
    """Bind tool responses to prior assistant calls and reject ambiguous IDs.
    A potentially mutating call invalidates previous observations, even if its
    response is missing or erroneous. A later complete response can refresh it.
    """
    writes = WRITES if domain == "retail" else AIRLINE_WRITES
    kinds = ("order", "user") if domain == "retail" else ("reservation", "user")
    reads = {"get_order_details", "get_user_details"} if domain == "retail" else {"get_reservation_details", "get_user_details"}
    fields = ("status", "cancel_reason", "address") if domain == "retail" else ("status", "total_baggages", "nonfree_baggages")
    calls = {}
    seen_calls = set()
    events = []
    for m in messages:
        if m["role"] == "assistant":
            for c in m.get("tool_calls") or []:
                if c["id"] in seen_calls:
                    raise ValueError("duplicate tool call ID")
                seen_calls.add(c["id"])
                args = c["arguments"]
                kind = next((k for k in kinds if k+"_id" in args),None)
                if c["name"] in writes and kind:
                    events.append({"seq": len(events), "kind": kind,
                                   "entity": args[kind + "_id"], "state": None,
                                   "source": c["id"]})
                calls[c["id"]] = c
        elif m["role"] == "tool":
            c = calls.pop(m["id"], None)
            if not c or m.get("error") is not False:
                continue
            if c["name"] not in writes | reads:
                continue
            try:
                obj = json.loads(m["content"])
            except (TypeError, ValueError):
                continue
            if not isinstance(obj, dict):
                continue
            kind = next((k for k in kinds if k+"_id" in obj),None)
            if kind is None:
                continue
            entity = obj.get(kind + "_id")
            if not isinstance(entity, str) or c["arguments"].get(kind + "_id") != entity:
                continue
            state = {k: obj[k] for k in fields if k in obj}
            if "address" in state and isinstance(state["address"], dict):
                state["address"] = {k: state["address"][k] for k in ADDRESS
                                    if k in state["address"]}
            events.append({"seq": len(events), "kind": kind, "entity": entity,
                           "state": state, "source": c["id"]})
    return events


def matching_call(msgs, action):
    return any(c["name"] == action["name"] and c["arguments"] == action["arguments"]
               for m in msgs if m["role"] == "assistant" for c in m.get("tool_calls") or [])


def unexpected_writes(msgs, action, domain="retail"):
    writes = WRITES if domain == "retail" else AIRLINE_WRITES
    # The reference action is a deliberately narrow allowlist, not a policy oracle.
    # Count all other write attempts, even explicit tool errors.
    return [c["id"] for m in msgs if m["role"] == "assistant"
            for c in m.get("tool_calls") or [] if c["name"] in writes
            and (c["name"] != action["name"] or c["arguments"] != action["arguments"])]


def run(root, domain="retail"):
    rows = []
    provenance = []
    for file in (f.replace("_retail_", "_"+domain+"_") for f in SOURCE_FILES):
        path = root / file
        raw = path.read_bytes()
        provenance.append({"file": file, "sha256": hashlib.sha256(raw).hexdigest()})
        obj = json.loads(raw)
        tasks = {t["id"]: target(t, domain) for t in obj["tasks"]}
        for s in obj["simulations"]:
            spec = tasks[s["task_id"]]
            if not spec:
                continue
            reqs, action = spec
            observations = events_from_messages(s["messages"],domain)
            predictions = [("exact_call", None, "success" if matching_call(s["messages"], action) else "unknown", None),
                           ("full_state", None, verify(reqs, observations)["verdict"], encoded_size(observations))]
            for budget in BUDGETS:
                for mode in ("recent", "target_latest"):
                    p = packet(observations, reqs, budget, mode)
                    predictions.append((mode, budget, verify(reqs, p)["verdict"], encoded_size(p)))
            # Exploratory scope guard, separate from the fixed-byte comparison.
            # Count scope evidence bytes as part of the serialized packet.
            p = packet(observations, reqs, 512)
            scope = unexpected_writes(s["messages"], action, domain)
            predictions.append(("exact_call_scope_exploratory", None,
                                "success" if matching_call(s["messages"], action) and not scope else "unknown",
                                None))
            predictions.append(("scope_gate_exploratory", None,
                                completion_gate(reqs, p, scope)["verdict"],
                                encoded_size({"events": p, "unexpected_write_ids": scope})))
            # No label is used in extraction, selection, or prediction.
            db = s["reward_info"]["db_check"]["db_match"]
            if type(db) is not bool:
                raise ValueError("unexpected DB label")
            for method, budget, verdict, size in predictions:
                rows.append({"file": file, "task_id": s["task_id"], "trial": s["trial"],
                             "simulation_id": s["id"], "action": action["name"],
                             "method": method, "budget": budget, "bytes": size,
                             "verdict": verdict, "db_match": db})
    return rows, provenance


def summary(rows):
    groups = collections.defaultdict(list)
    for r in rows:
        groups[(r["method"], r["budget"])].append(r)
    result = []
    for (method, budget), rs in groups.items():
        correct = sum((r["verdict"] == "success" and r["db_match"]) or
                      (r["verdict"] == "failure" and not r["db_match"]) for r in rs)
        fp = sum(r["verdict"] == "success" and not r["db_match"] for r in rs)
        fn = sum(r["verdict"] == "failure" and r["db_match"] for r in rs)
        decided = sum(r["verdict"] != "unknown" for r in rs)
        negative = sum(not r["db_match"] for r in rs)
        positive = len(rs) - negative
        sizes = [r["bytes"] for r in rs if r["bytes"] is not None]
        result.append({"method": method, "budget": budget, "n": len(rs), "db_positive": positive,
                       "db_negative": negative, "success": sum(r["verdict"] == "success" for r in rs),
                       "failure": sum(r["verdict"] == "failure" for r in rs),
                       "unknown": len(rs)-decided, "coverage": decided/len(rs),
                       "db_agreement_decided": correct/decided if decided else None,
                       "false_passes_vs_db": fp, "false_failures_vs_db": fn,
                       "false_pass_rate_vs_db": fp/negative if negative else None,
                       "mean_bytes": sum(sizes)/len(sizes) if sizes else None})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--domain", choices=("retail","airline"), default="retail")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows, provenance = run(args.source, args.domain)
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "predictions.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    report = {"provenance": provenance, "summary": summary(rows)}
    (args.output / "summary.json").write_text(json.dumps(report, indent=2)+"\n")
    print(json.dumps(report["summary"], indent=2))


if __name__ == "__main__":
    main()
