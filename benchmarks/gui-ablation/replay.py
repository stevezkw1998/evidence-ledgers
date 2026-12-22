"""Recompute point estimates from the public GUI study counts, entirely offline."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = {"correct_success", "correct_failure", "false_success", "false_failure",
          "direct_answers", "direct_errors"}
ARMS = {
    "format": ("ordinary_narrative", "ordinary_ledger", "direct_narrative", "direct_ledger"),
    "visual": ("ocr", "ocr_plus_visual"),
}


def check_counts(values):
    if any(type(x) is not int or x < 0 for x in values):
        raise ValueError("Counts must be nonnegative integers")


def rate(numerator, denominator):
    return numerator / denominator if denominator else None


def metrics(arm, successes, failures):
    """Count both error directions against their respective reference classes."""
    if set(arm) != FIELDS:
        raise ValueError("Unexpected or missing arm fields")
    check_counts([successes, failures, *arm.values()])
    cs, cf = arm["correct_success"], arm["correct_failure"]
    fs, ff = arm["false_success"], arm["false_failure"]
    if cs + ff > successes or cf + fs > failures:
        raise ValueError("Answers exceed a reference class")
    direct, wrong = arm["direct_answers"], arm["direct_errors"]
    if wrong > direct or wrong > fs + ff or direct - wrong > cs + cf:
        raise ValueError("Inconsistent direct-evidence subset")
    total = successes + failures
    answered = cs + cf + fs + ff
    return dict(arm, answered=answered, correct=cs + cf, abstained=total - answered,
                coverage=rate(answered, total), accuracy=rate(cs + cf, answered),
                risk=rate(fs + ff, answered), fs_rate=rate(fs, failures),
                ff_rate=rate(ff, successes))


def matched_fs(ledger, narrative, failures):
    """Uniformly thin each arm in expectation to the lower coverage."""
    if not ledger["coverage"] or not narrative["coverage"] or not failures:
        return None
    target = min(ledger["coverage"], narrative["coverage"])
    left = ledger["false_success"] * target / ledger["coverage"]
    right = narrative["false_success"] * target / narrative["coverage"]
    return (left - right) / failures


def summarize(name, study):
    successes = study["reference_successes"]
    failures = study["reference_failures"]
    arms = study["arms"]
    hist = study["groups_by_number_of_answers"]
    check_counts([successes, failures, *hist])
    if set(arms) != set(ARMS[name]) or len(hist) != len(arms) + 1:
        raise ValueError("Unexpected design")
    rows = {key: metrics(arms[key], successes, failures) for key in ARMS[name]}
    answers = sum(row["answered"] for row in rows.values())
    if sum(hist) != successes + failures or sum(i * n for i, n in enumerate(hist)) != answers:
        raise ValueError("Group histogram disagrees with arm counts")
    return rows


def percent(value):
    return "undefined" if value is None else f"{value:.1%}"


def table(name, study, rows):
    """Render the same count and rate columns as the report."""
    s, f = study["reference_successes"], study["reference_failures"]
    n = s + f
    hist = study["groups_by_number_of_answers"]
    print(f"\n{name} | {n} trajectories | {n * len(rows)} judgments | "
          f"{hist[0]} groups with no answers")
    lines = []
    for key, r in rows.items():
        a = r["answered"]
        line = (f"| {key} | {a}/{n} ({percent(r['coverage'])}) "
                f"| {r['correct']}/{a} ({percent(r['accuracy'])}) "
                f"| {r['false_success']}/{f} | {r['false_failure']}/{s} "
                f"| {r['abstained']} | {r['direct_errors']}/{r['direct_answers']} |")
        print(line)
        lines.append(line)
    return lines


def main():
    data = json.loads((HERE / "counts.json").read_text(encoding="utf-8"))
    report = (HERE / "README.md").read_text(encoding="utf-8").splitlines()
    print("Aggregate-only replay. Paired bootstrap intervals are not recomputed.")
    results = {}
    for name in ARMS:
        rows = results[name] = summarize(name, data[name])
        if any(line not in report for line in table(name, data[name], rows)):
            raise ValueError("The report tables and aggregate counts disagree")

    pilot = results["format"]
    deltas = []
    for policy in ("ordinary", "direct"):
        delta = matched_fs(pilot[policy + "_ledger"], pilot[policy + "_narrative"],
                           data["format"]["reference_failures"])
        if delta is None:
            raise ValueError("Undefined matched false-success contrast")
        deltas.append(delta)
        print(f"{policy} matched FS, ledger minus narrative: {100 * delta:+.2f} pp")
    print(f"Equal-policy mean: {100 * sum(deltas) / len(deltas):+.2f} pp")

    ocr, visual = results["visual"]["ocr"], results["visual"]["ocr_plus_visual"]
    both = data["visual"]["groups_by_number_of_answers"][2]
    if both != ocr["answered"] or any(r["correct_failure"] + r["false_failure"]
                                     for r in (ocr, visual)):
        raise ValueError("Expected nested answer sets and only success calls")
    print(f"Additional success calls: {visual['answered'] - both}, "
          f"correct: {visual['correct'] - ocr['correct']}, "
          f"false: {visual['false_success'] - ocr['false_success']}")
    for metric in ("coverage", "accuracy", "fs_rate"):
        print(f"Visual minus OCR {metric}: {100 * (visual[metric] - ocr[metric]):+.1f} pp")
    print("Count checks and report table checks passed.")


if __name__ == "__main__":
    main()
