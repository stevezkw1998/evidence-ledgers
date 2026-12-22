# GUI evidence ablation on CUAStepBench

**Supplementary technical report · Two negative results · Aggregate-only replay**

Would a ledger help a judge recognize failed GUI tasks? On 60 trajectories,
the judge abstained under all four conditions on **48** of them. Would showing
more of the screen history help? On 24 fresh trajectories, extra visual
evidence yielded **six more correct answers and five more false successes**.
Every answer in that second study called the task a success.

Both studies ended in **NO-GO**. We stopped before a larger experiment.
This supplement covers new follow-up work. The paper's experiments and
the repository's synthetic benchmark used different data.

## Check the counts offline

Run from the [repository root](../../) with Python 3.9+ and its standard library.

```sh
python3 benchmarks/gui-ablation/replay.py
python3 -m unittest discover -s benchmarks/gui-ablation -v
```

[The verifier](replay.py) reads [aggregate counts](counts.json), checks the
class totals and the histogram of answers per group, and compares its six
computed rows with the two tables below. It also computes the matched
false-success contrast and the change in answers with added images. Expect
**−0.44 percentage points** and **11 additional success calls**. The tests
use invented counts. Neither command accesses a network, model or dataset.

The counts are the starting point for verification. We report the paired
bootstrap intervals and valid draw counts from the frozen analyses. The
public files omit the original group-level pairings and sampling order, so
the verifier cannot regenerate those draws, audit the reference labels,
rebuild the evidence or repeat the judgments.

## How to read the results

Each trajectory had a binary human reference. Each judge could answer
success or failure, or abstain. Coverage divides answers by all trajectories.
Answered accuracy divides correct answers by answers. Different conditions
can select very different subsets, so higher answered accuracy alone can be
misleading. **FS** counts success calls on reference failures, divided by all
reference failures. **FF** reverses the direction and uses all reference
successes. Abstentions enter neither error numerator.

The last column of each condition table shows errors among answers the judge classified as supported
by direct evidence. Its denominator gives the number of such answers.
The risk over all answers is one minus answered accuracy. These are two
discrete risk–coverage points. The evidence categories carry no calibrated
probability. We had no comparable probability forecasts or independent
calibration split and report neither Brier scores nor ECE.

## 1. Same evidence, different presentation

**60 trajectories, 30 successes and 30 failures, 240 blinded judgments.**
We crossed narrative versus ledger presentation with two decision rules.
The ordinary rule allowed inference. The direct rule required explicit
evidence. Each trajectory received one judgment under each combination.

| Condition | Coverage | Answered accuracy | FS | FF | Abstentions | Direct errors/answers |
|---|---:|---:|---:|---:|---:|---:|
| ordinary_narrative | 8/60 (13.3%) | 6/8 (75.0%) | 2/30 | 0/30 | 52 | 0/4 |
| ordinary_ledger | 10/60 (16.7%) | 7/10 (70.0%) | 3/30 | 0/30 | 50 | 2/6 |
| direct_narrative | 3/60 (5.0%) | 2/3 (66.7%) | 1/30 | 0/30 | 57 | 1/3 |
| direct_ledger | 2/60 (3.3%) | 2/2 (100.0%) | 0/30 | 0/30 | 58 | 0/2 |

There were 217 abstentions in 240 judgments. The 100% cell rests on just
two answers. The raw ledger effect changed direction across rules, with one
more false success under the ordinary rule and one fewer under the direct rule.

**Evidence construction.** We extracted English OCR locally from the last
three distinct screens per trajectory, prioritizing text that shared terms
with the goal. We kept screen order, step indices and selected action
types. Both renderings carried the same selected information. The 1,200-byte
UTF-8 ceiling applied to evidence alone. Actual lengths could differ.
Sparse text can lose icons, spatial relationships and earlier evidence.

**Matching coverage.** Within each rule we reduced the higher answer rate
to the lower one in expectation. Multiply each arm's FS count by the lower
coverage divided by its own coverage. Subtract narrative from ledger and
divide by the original 30 reference failures. This matches answer rates
while allowing different trajectories to receive answers.

| Rule | Target answered | Expected FS, ledger | Expected FS, narrative | Rate difference |
|---|---:|---:|---:|---:|
| Ordinary | 8/60 | 2.40 | 2.00 | +1.33 pp |
| Direct | 2/60 | 0.00 | 0.67 | −2.22 pp |

Averaging the unrounded differences with equal weights gives **−0.44 pp**,
or about **0.13 fewer** false successes per rule. The descriptive 95%
interval was **[−4.53, +3.89] pp**. Only **4,348 of 5,000** paired draws
were defined. In the other 652, at least one condition had no answers.
Matched FF was zero with interval [0, 0] pp. There were no observed false
failures to resample.

**Decision.** All four conditions missed the 30% coverage floor. Expansion
also required an FS reduction of at least 8 pp and at least three fewer
expected false successes per rule on average, an upper interval endpoint
below zero, and all matched draws defined. Each of those requirements
failed. The sample requirements (at least 50 groups, at least 20 per class),
within-rule coverage gaps (at most 5 pp) and matched FF limits (estimate
at most +3 pp, upper endpoint at most +10 pp) passed. Low coverage leaves
both a stable ledger benefit and equivalence unestablished.

## 2. More visual evidence on fresh development tasks

**24 trajectories, 12 successes and 12 failures, 48 blinded judgments.**
Each pair shared the same goal, late-screen OCR narrative and ordinary
decision rule. The visual condition also supplied selected, masked images
and corresponding action types. We included early, intermediate and late
observations, plus selected post-edit screens where available. Of 164 frame
positions across the sample, eight were fully masked. All cases remained
in the analysis. This comparison tests a bounded evidence package.
It cannot isolate a particular image's effect or establish performance with
a complete trace.

| Condition | Coverage | Answered accuracy | FS | FF | Abstentions | Direct errors/answers |
|---|---:|---:|---:|---:|---:|---:|
| ocr | 7/24 (29.2%) | 3/7 (42.9%) | 4/12 | 0/12 | 17 | 1/3 |
| ocr_plus_visual | 18/24 (75.0%) | 9/18 (50.0%) | 9/12 | 0/12 | 6 | 3/10 |

Seven pairs received two success calls and six pairs received two
abstentions. All 11 changes went from abstention to success. Six agreed
with the reference and five did not. The judge never called a task a
failure in either condition, so zero FF offers little reassurance.

| Visual minus OCR | Difference | Paired descriptive 95% interval |
|---|---:|---:|
| Coverage | +45.8 pp | [+25.0, +66.7] pp |
| Answered accuracy | +7.1 pp | [−25.2, +44.4] pp |
| Correct / all | +25.0 pp | [+12.5, +37.5] pp |
| False-success rate | +41.7 pp | [+16.7, +66.7] pp |
| False-failure rate | 0.0 pp | [0.0, 0.0] pp |

**Decision.** Visual coverage cleared 70%, with a 95% interval of
[58.3%, 91.7%]. The judge answered nine cases in each reference class
(minimum seven). All 5,000 visual accuracy draws were defined. FF met
the two-error ceiling. Three checks failed. Answered accuracy was 50%
against a 75% minimum. Its interval [37.5%, 62.5%] missed the required
50% lower bound, which applied to both coverage and accuracy. FS was
9/12 against a maximum of 2/12. We did not start a held-out format test.

## Study design and limits

- **Source.** We used the binary trajectory-level `judge_result` in
  [ZJUSCL/CUAStepBench at revision f6c5581](https://huggingface.co/datasets/ZJUSCL/CUAStepBench/blob/f6c558103e5ad092db0b09005a87e7380d62e510/README.md).
  The card describes a single human annotator. We did not independently
  replay the final application state. Of 278 trajectories, we reserved
  all 29 web trajectories and sampled only desktop and mobile runs.
- **Sampling.** We used seeded hash ordering within source and outcome
  quotas, taking at most one trajectory per proxy group. Grouping used
  task identity, normalized goals, goal templates, text similarity and
  final-screen identity. We used broader similarity rules for study 2,
  excluding 74 records in groups touching study 1 and then 79 records
  flagged by a privacy keyword filter. Related tasks may remain.
  The balanced samples do not estimate deployment prevalence.
- **Blinding.** We locked each design and its inputs locally before
  judgments and sealed judgments before joining the reference outcomes.
  These were local controls without external preregistration. The sampler
  used labels for balance. Judges received no reference labels, terminal
  self-reports or action arguments. Both studies requested the same model
  configuration. Each study used 12 fresh model contexts,
  with 20 judgments per context in study 1 and four in study 2. Conditions
  for a given task used different contexts. Isolation relied on instructions.
  There was no independently verifiable model snapshot or viewing telemetry.
- **Uncertainty.** Each study resampled whole paired groups with replacement
  within reference class, 5,000 times. Seeds were 20261222 and 20261223,
  respectively. Intervals use the 2.5th and 97.5th percentiles of defined
  estimates. They describe variation across sampled tasks conditional on
  these runs. They exclude variation across model versions and judge batches.
  The second study is exploratory and offers no independent confirmation
  of a format effect.

## Release boundary

The [pinned dataset card](https://huggingface.co/datasets/ZJUSCL/CUAStepBench/resolve/f6c558103e5ad092db0b09005a87e7380d62e510/README.md)
lists MIT and identifies multiple upstream benchmarks. We make no claim
about redistribution rights for individual upstream assets. This supplement
contains our own methods description, anonymous counts and original Python
code and tests. The [repository MIT license](../../LICENSE) covers the new
code and tests. It grants no rights in third-party material.

No screenshots, trajectories, OCR excerpts, task identifiers, individual
labels or predictions, prompts, or model transcripts are included. The
`groups_by_number_of_answers` histogram counts trajectories with zero, one,
and so on up to the number of conditions. It contains no task ordering.
