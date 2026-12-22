# Evidence receipts: public-log replay pilot (2026-12-22)

**Status:** usable experimental offline checker; not a new validated research
claim or a production authorization system. No model calls. No new trajectories.
No company/customer data. The original Evidence Ledgers Mini remains separate.

## What this tests
A tool call is not proof that the requested state changed. A returned target
state is not proof that *only* the desired change occurred. A trusted recorder
binds responses to their calls, invalidates old observations when a mutation is
attempted, retains only the newest record per object, and picks evidence for
explicit postconditions. An optional, conservative scope guard abstains if a
write attempt falls outside a declared exact-action allowlist.

The public historical [tau-bench results](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final)
provide the observed messages and separately computed database-match outcomes.
We extract **only** the task's one selected reference write and its expected
target fields; predictions use tool calls/responses, never rewards or judge
comments. Database match is stricter than the selected target fields. This is an
offline proxy comparison, not a replacement for the official benchmark.

## Results

All eligible logs from four published model files per domain: 160 retail runs
(10 tasks, 4 models × 4 trials) and 48 airline runs (3 tasks, 4 models × 4
trials). Repeated trials are not independent tasks.

| Method | Retail decided / 160 | Retail pass on DB failure / 40 | Airline decided / 48 | Airline pass on DB failure / 23 |
|---|---:|---:|---:|---:|
| Exact expected call | 123 | 3 | 36 | 11 |
| Latest state, unbounded compact events | 153 | 3 | 48 | 11 |
| Latest per entity, most recent first, 512 bytes | 148 | 3 | 47 | 11 |
| Target entity latest, 512 bytes | 153 | 3 | 48 | 11 |
| Exact call + scope guard (exploratory) | 104 | 0 | 23 | 0 |
| Target state + scope guard (exploratory) | 134 | 0 | 35 | 0 |

The target selector retained the full compact-state verdict coverage with a
mean evidence size of 253 bytes retail and 159 bytes airline (vs 384 and 347
bytes for the 512-byte recent baseline). This is a simple target-aware
projection, not a demonstrated novel compression algorithm.

The broader DB mismatch exposed a real limitation of target-only checking.
Three retail passes on DB failures were repeats of task 33, where the
requested address change succeeded but another order was cancelled. The
scope guard was designed after observing those retail discrepancies; the
airline domain was then scored with the same rule. On these two cohorts,
14 passes on 63 DB failures became unknown; **18 of 145 DB successes also
became unknown**. With scope enabled, 127 successes, 42 failures and 39
unknowns remained. The exact-call + scope baseline produced the same passing
set counts, so this does not establish improved safe acceptance over that
simple baseline. State evidence additionally provided 42 explicit failure
decisions. The scope packet includes its list of unexpected call IDs and
has no fixed total byte ceiling; do not compare it as a 512-byte method.
No inference about general error rates or statistical significance is warranted
from 13 tasks. See [protocol](protocol.md), [retail predictions](results/predictions.csv),
[retail summary](results/summary.json), [airline predictions](airline-results/predictions.csv),
[airline summary](airline-results/summary.json).

## Reproduce
Python 3.9+ and standard library. Obtain source files from the exact commit:
```sh
git clone --filter=blob:none --no-checkout https://github.com/sierra-research/tau2-bench.git tau-bench
git -C tau-bench sparse-checkout set data/tau2/results/final
git -C tau-bench checkout 9daa383b5fe51615248e320759c86a9e100ba5fa
python3 benchmarks/receipts/tau_retail.py --source tau-bench/data/tau2/results/final --output /tmp/receipt-retail
python3 benchmarks/receipts/tau_retail.py --domain airline --source tau-bench/data/tau2/results/final --output /tmp/receipt-airline
diff -r benchmarks/receipts/results /tmp/receipt-retail
diff -r benchmarks/receipts/airline-results /tmp/receipt-airline
python3 -m unittest discover -v
```
Each summary includes SHA-256 of four source files. The published predictions
contain only source identifiers, verification verdicts, sizes and DB labels,
not raw messages, screenshots, addresses or payment information. Source
material remains attributed to Sierra Research under its repository license.

## API and integration

Run a synthetic example from the command line:

```sh
python3 -m receipts benchmarks/receipts/examples/confirmed.json --require-scope
```

```python
from receipts import packet, verify, completion_gate
requirements = [{"kind":"ticket","entity":"T1","equals":{"status":"closed"}}]
events = [{"seq":0,"kind":"ticket","entity":"T1","state":{"status":"closed"},
           "source":"trusted-tool-result-1"}]
selected = packet(events, requirements, 512)
assert verify(requirements, selected)["verdict"] == "success"
# Supply this only if a trusted full-capture scope audit actually ran:
assert completion_gate(requirements, selected, [])["verdict"] == "success"
```
Example Inspect AI scorer: [integration](../../integrations/inspect_scorer.py).
This requires Python 3.12 (tested) and optional Inspect AI 0.3.298:
```sh
python -m pip install -r integrations/requirements-inspect.txt
python -m integrations.inspect_smoke
```
The smoke test runs through Inspect with a mock model, and checks verified
success, missing metadata, and scope unknown. It is not an upstream
integration or a claim of adoption. Supply trusted recorder metadata as
`Sample.metadata["evidence_receipt"]` with requirements, events, and (when
available) unexpected_write_ids. The scorer produces proportions verified
successful and resolved, **not** accuracy.

## Limitations and prior work
- Trusted complete recorder is a prerequisite. Arbitrary agent-authored or
  clipped traces cannot establish freshness; the library does not authenticate
  receipts, establish causal accomplishment, enforce permissions, or inspect
  the complete environment. The domain adapter assumes source-log order and
  known tool schemas; concurrent conflicting writes and hidden side effects
  require backend versioning or transactional read-back. It does not certify
  repeated identical writes as safe; the allowlist is not a general policy.
- The task reference provides exact target arguments. Most natural-language
  tasks cannot obtain those for free. This pilot tests known postconditions, not
  extraction of those conditions from natural-language requests. Partial
  success, read-only tasks, full financial state and alternate valid plans
  remain unresolved.
- [AgentRewardBench](https://arxiv.org/abs/2504.08942) has expert outcome
  annotations and web trajectories. We inspected the released schema at
  dataset revision b6d17e646009d6cb63d5dd7be78807b680693f61, one WebArena
  example and the official annotations CSV. It is not directly compatible
  with this typed-state verifier: browser observations need independent
  postcondition extraction. No AgentRewardBench scores are claimed.
- [Who Verifies the Agent's Success Claim?](https://arxiv.org/abs/2610.29609)
  already separates reported claims, trace evidence and a replayable audit
  policy; [Failure-Transparent Agents](https://arxiv.org/abs/2609.35732)
  tests structured evidence contracts; [Trial by Trace](https://arxiv.org/abs/2610.32285)
  audits harness-level reliability. Do not claim a new general evidence
  ledger, false-success concept or audit gate. The present work is an
  engineering pilot with exact structured postconditions and byte accounting.

**Decision:** publish the tested reusable prototype and transparent negative
comparison, not a new paper claiming novelty. A credible next step would
need independently defined multi-object postconditions/side-effect policies,
a substantially broader task set, and stronger target-aware state baselines
with equivalent scope and budget.
