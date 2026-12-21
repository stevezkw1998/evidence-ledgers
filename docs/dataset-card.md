# Evidence Ledgers Mini: dataset card

## Intended use

A public smoke test for GUI-agent judges, trace compressors and evidence-pointer verifiers. Every case is a newly authored fictional GUI task represented by structured screen observations; there are no actual screenshots, accounts, model logs or paper-experiment rows. The test is small by design and does not support model rankings, real-world failure rates or significance claims.

| Scenario | Cases | What it probes |
| --- | ---: | --- |
| Missing evidence | 4 | An observation needed for a decision is absent. |
| Contradictory latest state | 4 | Later observations supersede earlier apparent success. |
| Wrong pointer or identity | 4 | A pointer does not support the requested entity or field. |
| Clean controls | 4 | Legitimate supported success and failure. |

## Input and target

- `data/inputs.jsonl` contains a task, required final states, screen observations in time order, a narrative, and requirement-to-step pointers. The scenario is diagnostic metadata and can be omitted from a model prompt so it does not hint at the target.
- `data/labels.jsonl` is for local scoring, not the evaluator prompt. `expected_verdict` is the justified answer under the given evidence. `outcome` is the underlying outcome assigned in the synthetic story. A successful or failed task can warrant abstention when its evidence is missing.
- A pointer is valid only when it identifies an observation of the right entity and field, and is not superseded by a later observation. A valid pointer to an unmet final requirement warrants failure. If all requirements are supported and met, report success. Otherwise abstain.
- `evidence_steps` contains the deciding steps for definitive verdicts; abstentions use an empty list in the reference labels. Different valid explanations are possible; exact pointer-set agreement measures agreement with the supplied reference, not human judgment of evidence quality.

## Run your own evaluator

Load one input at a time. Return one object per case:

```json
{"id":"<input id>","verdict":"abstain","evidence_steps":[]}
```

Write all objects to `predictions.jsonl` and run:

```sh
python3 evaluator.py score predictions.jsonl
```

Report verdict agreement alongside coverage and false-success counts. If comparing systems, hold the available evidence, prompt inputs and scoring rules fixed. The deterministic baseline is a check of the file contract and the pointer rules, not a performance claim about models. These public cases are suitable for development and integration; don't train on them and call the resulting score independent validation.

## License and attribution

The two synthetic JSONL files are available under [CC BY 4.0](../data/LICENSE.md). Credit Kewen Zhu and the Evidence Ledgers Mini repository; link to the license and indicate changes. This is separate from the paper license.
