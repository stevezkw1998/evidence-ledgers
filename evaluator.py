"""Reference evidence verifier and scorer for the synthetic mini-suite."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path


DATA = Path(__file__).resolve().parent / "data"
VERDICTS = ("success", "failure", "abstain")


def load_rows(path):
    """Load a JSONL file keyed by ID; reject malformed or duplicate records."""
    rows = {}
    with open(path, encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc.msg}") from exc
            if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"]:
                raise ValueError(f"{path}:{line_no}: expected a record with a nonempty string ID")
            if row["id"] in rows:
                raise ValueError(f"{path}:{line_no}: duplicate ID {row['id']!r}")
            rows[row["id"]] = row
    return rows


def verify(case):
    """Resolve the supplied ledger conservatively using only visible input."""
    steps = case["steps"]
    by_id = {step["id"]: step for step in steps}
    latest = {(step["entity"], step["field"]): step["id"] for step in steps}

    pointers = defaultdict(list)
    for claim in case["ledger"]:
        pointers[claim["requirement_id"]].append(claim["step_id"])

    supported, contradicted = set(), set()
    num_matches = 0
    for requirement in case["requirements"]:
        offered = pointers[requirement["id"]]
        if len(offered) != 1:
            continue
        step = by_id.get(offered[0])
        key = (requirement["entity"], requirement["field"])
        if step is None or (step["entity"], step["field"]) != key or step["id"] != latest[key]:
            continue
        if step["value"] == requirement["expected"]:
            supported.add(step["id"])
            num_matches += 1
        else:
            contradicted.add(step["id"])

    # Evidence is decision-minimal: cite contradictions for failure, all
    # matching requirements for success, and no decisive evidence for abstain.
    if contradicted:
        verdict, evidence = "failure", contradicted
    elif case["requirements"] and num_matches == len(case["requirements"]):
        verdict, evidence = "success", supported
    else:
        verdict, evidence = "abstain", set()

    return {"id": case["id"], "verdict": verdict, "evidence_steps": sorted(evidence)}


def matching_ids(expected, actual, name):
    missing = sorted(set(expected) - set(actual))
    unknown = sorted(set(actual) - set(expected))
    if missing or unknown:
        raise ValueError(f"{name} ID mismatch: missing={missing!r}; unknown={unknown!r}")


def evidence_set(value, allowed, row_id, name):
    if not isinstance(value, list) or any(not isinstance(step, str) for step in value):
        raise ValueError(f"{name} {row_id!r}: evidence_steps must be a list of strings")
    result = set(value)
    if len(result) != len(value):
        raise ValueError(f"{name} {row_id!r}: duplicate evidence step IDs")
    unknown = sorted(result - allowed)
    if unknown:
        raise ValueError(f"{name} {row_id!r}: unknown evidence step IDs: {unknown!r}")
    return result


def score(inputs, labels, predictions):
    """Compare predictions with evidence-conditioned verdicts and actual outcomes."""
    if not inputs:
        raise ValueError("cannot score an empty suite")
    matching_ids(inputs, labels, "label")
    matching_ids(inputs, predictions, "prediction")
    count = Counter()
    verdict_matches = evidence_matches = false_successes = outcome_failures = 0
    for row_id, case in inputs.items():
        pred, label = predictions[row_id], labels[row_id]
        verdict = pred.get("verdict")
        expected = label.get("expected_verdict")
        outcome = label.get("outcome")
        if verdict not in VERDICTS:
            raise ValueError(f"prediction {row_id!r}: invalid verdict {verdict!r}")
        if expected not in VERDICTS or outcome not in ("success", "failure"):
            raise ValueError(f"label {row_id!r}: invalid expected verdict or outcome")
        valid_steps = {step["id"] for step in case["steps"]}
        predicted_steps = evidence_set(pred.get("evidence_steps"), valid_steps, row_id, "prediction")
        expected_steps = evidence_set(label.get("evidence_steps"), valid_steps, row_id, "label")

        count[verdict] += 1
        verdict_matches += verdict == expected
        evidence_matches += predicted_steps == expected_steps
        outcome_failures += outcome == "failure"
        false_successes += outcome == "failure" and verdict == "success"

    n = len(inputs)
    resolved = count["success"] + count["failure"]
    return {
        "cases": n,
        "verdict_counts": {label: count[label] for label in VERDICTS},
        "verdict_matches": verdict_matches,
        "verdict_accuracy": verdict_matches / n,
        "resolved": resolved,
        "coverage": resolved / n,
        "underlying_failures": outcome_failures,
        "false_successes": false_successes,
        "false_success_rate": false_successes / outcome_failures if outcome_failures else None,
        "exact_evidence_matches": evidence_matches,
        "exact_evidence_match_rate": evidence_matches / n,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    baseline = commands.add_parser("baseline", help="write reference verifier predictions")
    baseline.add_argument("--inputs", type=Path, default=DATA / "inputs.jsonl")
    baseline.add_argument("--output", type=Path, required=True)
    scorer = commands.add_parser("score", help="score fully aligned evaluator predictions")
    scorer.add_argument("--inputs", type=Path, default=DATA / "inputs.jsonl")
    scorer.add_argument("--labels", type=Path, default=DATA / "labels.jsonl")
    scorer.add_argument("predictions", type=Path)
    args = parser.parse_args(argv)

    try:
        inputs = load_rows(args.inputs)
        if args.command == "baseline":
            if args.output.resolve() in {args.inputs.resolve(), (DATA / "labels.jsonl").resolve()}:
                raise ValueError("refusing to overwrite benchmark inputs or labels")
            rows = "".join(json.dumps(verify(case), ensure_ascii=False) + "\n"
                           for case in inputs.values())
            with args.output.open("w", encoding="utf-8") as stream:
                stream.write(rows)
        else:
            report = score(inputs, load_rows(args.labels), load_rows(args.predictions))
            print(json.dumps(report, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
