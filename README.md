# Evidence Ledgers

**[Paper page: abstract and citation](https://stevezkw1998.github.io/evidence-ledgers/paper/)**

**Evidence Ledgers Mini** is a 16-case synthetic benchmark for GUI-agent evaluation. It tests whether an evaluator can judge a compressed trajectory or should abstain because evidence is missing.

Suppose an agent must close two tickets. If both are visibly closed, the verdict is `success`. A ticket shown still open means `failure`. If the trace only shows that the second ticket was viewed, the evaluator should `abstain`.

**[Try the interactive browser demo](https://stevezkw1998.github.io/evidence-ledgers/demo/)** · [Run the 16-case benchmark](#run-the-16-case-benchmark) · [Hugging Face dataset](https://huggingface.co/datasets/stevezkw/evidence-ledgers-mini) · [Dataset card](docs/dataset-card.md)

[Workshop abstract and acceptance listing](https://trustmoreai.github.io/workshop2026/#accepted-papers) · [OpenReview record](https://openreview.net/forum?id=XwNPAKZpAy) · [How to cite](#cite)

This repository accompanies *Evidence Ledgers for Auditing Compressed GUI-Agent Trajectories* by Kewen Zhu.

Accepted for oral presentation at TRUSTMORE 2026, co-located with IEEE BigData 2026. This repository does not represent an IEEE proceedings publication. An arXiv submission is under consideration; no public arXiv identifier is listed here yet.

## GUI evidence ablation on CUAStepBench

The [supplementary technical report and offline count verifier](benchmarks/gui-ablation/README.md)
cover two separate studies of real desktop and mobile GUI trajectories. All four
format and evidence-policy conditions abstained on 48 of 60 trajectories. In a
fresh 24-trajectory comparison, adding screenshots to OCR yielded 11 more
answers, including five additional false successes. Both studies stopped at
their decision thresholds. The release contains aggregate results only.

## Experimental receipt verifier and public-log pilot

A separate, dependency-free [postcondition receipt checker](receipts.py)
returns success, failure or unknown from trusted state observations. The
[public τ-bench replay pilot](benchmarks/receipts/README.md) covers 208 historical
runs across 13 tasks in retail and airline. It includes exact-call and
state-recency baselines, byte budgets, an exploratory write-scope guard,
and an offline-tested [Inspect AI scorer](integrations/inspect_scorer.py).
It is not the manuscript's original experiment, a proof of new scientific
novelty, or a production authorization system.

## Run the 16-case benchmark

The benchmark contains four groups covering missing evidence, contradictory final state, wrong evidence pointers, and clean controls. It is a compact GUI-agent evaluation smoke test rather than a claim about broad model performance.

```sh
git clone https://github.com/stevezkw1998/evidence-ledgers.git
cd evidence-ledgers
python3 evaluator.py baseline --output /tmp/evidence-ledgers-predictions.jsonl
python3 evaluator.py score /tmp/evidence-ledgers-predictions.jsonl
```

No API key, model download, or pip install is needed. To plug in an evaluator, read [inputs](data/inputs.jsonl), emit one JSONL prediction per case, and run the scorer. Predictions use `id`, `verdict`, and `evidence_steps`. Never include the [reference labels](data/labels.jsonl) in evaluator input. These are synthetic cases and are separate from the paper's experiments.

[Machine-readable manifest](benchmark.json) · [JSON Schema](schema/records.schema.json) · [Agent quick start](AGENTS.md)

## What the paper found

At the **1,200-byte summary ceiling**, auditors gave a success/failure verdict rather than abstaining in **42 of 60 ledger judgments**, versus **19 of 60 narrative judgments**. That's **coverage, not accuracy**. The judgments include repeats on 30 recorded trajectories from 15 task families; they are not 60 independent tasks. The comparison changes the prompt, structure and evidence policy together, so it does not isolate the effect of the ledger format.

## Try a 30-second synthetic example

Requires Python 3; no dependencies, network access, or model API.

```sh
python3 demo.py
python3 -m unittest -v
```

A fictional GUI task requires closing tickets T-101 and T-102:

| Input | What the toy auditor can verify | Verdict |
| --- | --- | --- |
| Narrative: “The agent closed T-101 and viewed T-102.” | T-101 is closed; T-102 has no closing evidence. | Abstain |
| Ledger: each closure claim points to its matching screen step. | Both closures are directly supported by the synthetic trace. | Success |
| Same ledger, but T-102 points to T-101's screen. | The pointer does not support the second claim. | Abstain |

The toy checker uses exact matches against invented screen facts. It demonstrates why a claim should point to evidence and why missing evidence should not be treated as failure. It is **not** the paper's experiment, dataset, or model-based evaluation pipeline. The repository does not include original screenshots, traces, or auditor logs.

## Cite

If you discuss the paper, cite the manuscript rather than the toy demo. The public record below can be cited while the arXiv submission is pending. Use the public arXiv record once it is available.

```bibtex
@unpublished{zhu2026evidenceledgers,
  author = {Zhu, Kewen},
  title  = {Evidence Ledgers for Auditing Compressed {GUI}-Agent Trajectories},
  year   = {2026},
  note   = {Accepted for oral presentation at TRUSTMORE 2026},
  url    = {https://openreview.net/forum?id=XwNPAKZpAy}
}
```

When opening an issue, please use synthetic or scrubbed examples; don't attach private GUI traces or credentials.

## License

- **Code:** the original Python code and tests in this repository are available under the [MIT License](LICENSE).
- **Synthetic benchmark data:** the two JSONL files in `data/` are available under [CC BY 4.0](data/LICENSE.md). Credit **Kewen Zhu, Evidence Ledgers Mini**, link to this repository and the license, and indicate any modifications.
- **Paper and original research materials:** neither repository license changes the manuscript's separate license or covers the original experimental data, screenshots, or third-party materials.
