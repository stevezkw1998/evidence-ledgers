# Evidence Ledgers

**Can a compressed GUI-agent trace still support an audit?** This is the companion repository for *Evidence Ledgers for Auditing Compressed GUI-Agent Trajectories* by Kewen Zhu.

[Workshop abstract and acceptance listing](https://trustmoreai.github.io/workshop2026/#accepted-papers) · [OpenReview record](https://openreview.net/forum?id=XwNPAKZpAy) · [How to cite](#cite)

Accepted for oral presentation at TRUSTMORE 2026, co-located with IEEE BigData 2026. This repository does not represent an IEEE proceedings publication. An arXiv submission is under consideration; no public arXiv identifier is listed here yet.

**[Try the interactive browser demo](https://stevezkw1998.github.io/evidence-ledgers/demo/)** — make your own audit verdict, then reveal the evidence. No sign-in or setup.

## Run the 16-case benchmark

**Evidence Ledgers Mini** is a dependency-free GUI-agent evaluation smoke test with four groups: missing evidence, contradictory final state, wrong evidence pointers, and clean controls.

```sh
git clone https://github.com/stevezkw1998/evidence-ledgers.git
cd evidence-ledgers
python3 evaluator.py baseline --output /tmp/evidence-ledgers-predictions.jsonl
python3 evaluator.py score /tmp/evidence-ledgers-predictions.jsonl
```

No API key, model download, or pip install. To plug in your own evaluator, read [inputs](data/inputs.jsonl), write JSONL predictions, and run the same scorer. Never include the [reference labels](data/labels.jsonl) in evaluator input. These are synthetic cases, **not** the paper's experiments.

[Hugging Face Datasets mirror](https://huggingface.co/datasets/stevezkw/evidence-ledgers-mini) · [Dataset card](docs/dataset-card.md) · [Machine-readable manifest](benchmark.json) · [JSON Schema](schema/records.schema.json) · [Agent quick start](AGENTS.md)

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
