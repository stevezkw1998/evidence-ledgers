# Pilot protocol, 2026-12-22
Exploratory implementation, not a preregistered study.

Retail: four public result files, all trials for tasks with exactly one
reference write from cancellation or address change. Whole-DB match is an
independent outcome proxy, not identical to target-field satisfaction.
The three false passes on a single task motivated an exploratory exact-write
allowlist guard; it abstains on unexpected write attempts, not declares failure.
The guard was developed on retail, so retail guard results are in-sample.

Before scoring airline outcome labels: apply the same guard, 512-byte target
snapshot selection, same exact-call baseline, and same other budget settings to
the four corresponding airline files. Include all trials where exactly one
reference write is cancellation or baggage update (fields returned by public
tool contracts). No changes to guard based on airline results. Payment/refund
details and complete DB equivalence are not independently verified by this
method. No claim of held-out population generalization; tasks may share designs.
