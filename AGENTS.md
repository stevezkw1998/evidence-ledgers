# Evidence Ledgers: agent quick start

- **Goal:** Evaluate whether a compressed GUI-agent trajectory contains enough evidence to determine an outcome. This repository ships invented state observations, not raw GUI logs or the paper's experimental dataset.
- **Run (Python 3.9+, standard library only):**
  `python3 evaluator.py baseline --output /tmp/evidence-ledgers-predictions.jsonl`
  then `python3 evaluator.py score /tmp/evidence-ledgers-predictions.jsonl`.
- **Run tests:** `python3 -m unittest discover -v`.
- **Integrate:** Give your evaluator only `data/inputs.jsonl`, one JSON object per line. Do not send `data/labels.jsonl` to it. Emit JSONL with `id`, `verdict` (`success`, `failure`, or `abstain`) and `evidence_steps` (source-step IDs). Score locally against the held-out-from-prompt labels. The labels are public and are not a secret test set.
- **Discover:** `benchmark.json` lists canonical data, schemas, and entry points. `docs/dataset-card.md` describes provenance, evidence rules, and intended use.
- **Interpret:** Coverage is the share of non-abstentions; it is not accuracy. Never call this synthetic smoke test a reproduction of the manuscript or a comparative model benchmark.
- **Cite:** See `CITATION.cff` and the [README](README.md#cite). Do not treat the workshop acceptance or arXiv submission number as a formal publication.

- **Experimental public-log receipt pilot:** see `benchmarks/receipts/README.md` for the pinned τ-bench source, exact reproduction commands, results and limitations; `receipts.py` is the dependency-free API. The optional Inspect AI scorer has a mock-model smoke test. Do not conflate this with the 16 synthetic cases or the paper.
