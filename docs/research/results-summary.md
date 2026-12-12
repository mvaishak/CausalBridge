# Results summary

## Final study, December 2026 (submitted report)

These are the results in the [submitted final report](../../final-report/v5/report.pdf), from the experimental snapshot `53b5158`. Track A means are over three runs per configuration.

| Study | Independent units and repeated observations | Supported result |
| --- | --- | --- |
| Track A holdout, prespecified (Luna R2) | 30 new graph groups, 150 questions (90 answerable, 60 unanswerable), frozen Dec 8; 3 runs | 68.3 right and 0.7 wrong of 90 answerable; the other 21.0 broke the output format. No answer to any unanswerable question. Grok R2: 75.3 right, 11.0 wrong, 3.7 withheld. [Source](../../artifacts/track-a-hosted/README.md). |
| Track A exploratory checks (post-freeze) | Same 150 questions; offline rescoring and replay | Strict-format Luna R2: 87.0 right, 1.0 wrong. Enforcing the keyword check on Grok R2 stopped 4.0 wrong and withheld 9.0 right. A second reading by Luna stopped 10.0 of Grok's 11.0 wrong and withheld 0 right. With the correct reading supplied (O1), both models released 0 wrong. [Source](../../artifacts/track-a-hosted/README.md). |
| Track A model alone (D0, post-freeze) | Same 150 questions; 3 runs each for strict-format Luna and Grok | Luna alone: 88.3 right, 0.7 wrong, 0 unanswerable answered. Grok alone: 80.0 right, 10.0 wrong, 19.0 unanswerable answered (always "positive"); wrong share 26.6% vs 12.7% with tools. The comparison changes prompt, tools and checks together. [Source](../../artifacts/track-a-hosted/README.md). |
| Track B final (Luna, with and without ANM card) | 98 cases, one response per case and condition: 40 synthetic arrows, 30 synthetic controls, 14 Chambers, 14 Sachs (96 scored) | Synthetic: the ANM card raised right arrows 6→22 and wrong 3→13; all 56 arrows with the card matched ANM, including 10 control violations. Screening (exploratory) gave 21 right, 8 wrong, 8 violations. The citation checker stopped no wrong arrow. [Source](track-b-final-consolidation-20261209.md); [replay](track-b-reproducibility-index-20261209.md). |

## Earlier studies

The rows below are the midterm pilot and the exploratory follow-ups that preceded the final study.

| Study | Independent units and repeated observations | Supported result |
| --- | --- | --- |
| Track A | 10 graph groups, 50 questions, 102 model stages | 1 correct and 1 wrong release; 21 correct unanswerable abstentions; 24 missed answerable cases without execution error and 3 planning errors. Coverage 2/50. [Source](../reviews/final-track-a-evaluation.md). |
| Original Track B | 17 pairs, seven source groups, 136 LLM generations; 128-row ANM | E4/S0 and S1 each had 6 correct, 8 wrong, 3 abstentions and copied all 14 released ANM directions. Checker changed no E4 release. [Source](../reviews/final-track-b-evaluation.md). |
| Integrated Track B | 38 opened pairs, 304 scheduled model responses across conditions; ANM uses up to 512 rows | E4/S0 and S1 each had 13 correct, 13 wrong, 11 model abstentions and 1 binding failure; ANM-only had 12 method abstentions. E4 checker suppressed 3 correct outputs. No blind holdout claim. [Source](../reviews/final-track-b-integrated-38.md). |
| Thinking ablation | 17 opened pairs, 136 matched inputs, 272 calls | Thinking-on increased correct yield in the tested matched inputs, but did not repair the wrong E4 ANM arrows. One execution failure. [Source](../reviews/qwen3-thinking-ablation-8192-4096-01.md). |
| Diagnostic v3 | 17 opened pairs from seven groups, five arms × two thinking settings = 170 calls | 82 correct, 47 wrong, 40 abstentions, 1 execution failure before verification. Three checker rejections overlap abstentions. Wrong plain cues produced 17/17 wrong directions with thinking off and 11/17 with thinking on. This demonstrates cue sensitivity under the tested prompt, not causal truth or resistance guarantees. [Frozen archive](../../artifacts/diagnostic-v3/cue-investigation-v3-7d4a408-complete-01.tar.gz); [reconciliation](../reviews/branch-lineage-provenance-reconciliation.md). |
| ANM mechanism | 24 independent synthetic base worlds, 192 repeated factorial cells | At 256/256, independent additive noise gave 24/24 correct; paired cause-dependent spread gave 2 correct, 17 wrong, 5 abstentions. This demonstrates a mechanism under generating assumptions, not a real-world root cause. [Source](../reviews/anm-mechanism-study-v1.md). |
| ANM adequacy rules | Saved 17 and 38 real pairs, multiple replayed policies | Some rules remove wrong releases but also withhold correct ones; no validated production gate. [Source](../reviews/anm-adequacy-policy-comparison-v1.md). |
| Synthetic counterfactual cue | 24 prepared synthetic mechanisms, 96 planned calls | No verified live outcome. [Protocol](../experiments/diagnostic-counterfactual-study-v1.md). |

The studies use different sample preparation, model budgets, prompt/output contracts and scoring definitions. No pooled accuracy estimate is supported.

## Hosted controlled-cue follow-up, December 8, 2026

The completed hosted experiment has 79 correct, 2 wrong, 4 abstained and 0 failed responses across 85 cells. Relative to historical Qwen thinking-off and thinking-on configurations, susceptibility to misleading cues is much lower in this tested cohort: wrong plain cues produce 1/17 wrong hosted answers versus 17/17 and 11/17 historically. Provider and generation differences prevent a causal attribution to model capability alone.

Correct cues provide no observed gain over the hosted baseline of 16/17 correct and 1 abstention. Both wrong-cue variants corrupt D1028; warnings leave that error unchanged and resolve D1046's abstention. The checker accepts all hosted outputs because it checks diagnostic attribution rather than causal correctness. [Full results and limitations](../../artifacts/hosted-cue-cohort-20261208-135324/report.md).

These are exploratory observations on previously opened reference labels. Variable meanings and background knowledge may contribute to resistance; explanations and self-reported flags don't establish an internal mechanism or reliable assessment of statistical evidence. The evidence ablation tests names-only and anonymous numeric inputs while reusing the 17 combined-input baseline responses. Benchmark familiarity remains possible.

## Completed hosted evidence ablation, December 8, 2026

The 3 evidence conditions give 14 correct/0 wrong/3 abstained/0 failed for names only, 0/0/17/0 for anonymous measurements, and 16/0/1/0 for names plus measurements. Coverage and unweighted correct yield are 82.35%, 0% and 94.12%; weighted correct yields are 91.79%, 0% and 97.25%, using original weights totaling 6.081. Wrong yields are zero in all arms. No checker rejections occurred.

Combining measurements with names replaces D1006 and D1007 abstentions with correct answers and preserves all 14 names-only correct answers. D1046 remains abstained. The observed gain is 2/17 (+11.76 percentage points unweighted, +5.46 weighted); the descriptive source-family bootstrap interval includes zero (0 to +25 points). Both gains belong to one source family. Removing semantic names and units from numeric evidence changes 16 correct combined-input answers to abstentions.

These results are consistent with semantic information supporting coverage and measurements adding value for 2 cases, but don't identify internal mechanisms or establish generalization. The combined arm reuses 17 previous responses; the 34 new calls minimally change the opening to acknowledge available evidence. The comparison includes that wording difference and acquisition stage. Familiarity with the benchmark or numerical fingerprints remains possible. [Report](../../artifacts/hosted-evidence-ablation-20261208-140226/report.md), [paired transitions](../../artifacts/hosted-evidence-ablation-20261208-140226/paired-transitions.json).

## What the hosted follow-ups establish

- Reproducibility checks establish the saved schedule, unchanged evidence/schema/checker,
  native response bindings, exact reuse counts and offline scoring. They don't establish
  that a fresh call to the mutable model alias will give the same output.
- Exploratory observations: wrong-cue following is much lower than historical Qwen under
  these configurations; correct cues add no observed gain over the 16/17 baseline;
  combined evidence gives 2 more correct answers than names only. Both gains belong to
  the DWD family, and the descriptive source-family interval includes zero.
- Unresolved: whether semantic knowledge caused the observed behavior, whether familiar
  benchmark patterns contributed, and whether genuine statistical tool evidence can
  improve the names-and-measurements baseline without losing useful coverage.

The cue cards are controlled directional statements, not genuine statistical tool
results. The checker validates structured attribution, not causal truth. The current
results do not establish a reliable causal inference system or a general model ranking.

## Grok cross-family repeat, December 8, 2026

Completed 85 cue calls and 34 new ablation calls with Arunima's Track A profile:
`grok-4.20-0309-non-reasoning`, temperature 0, seed 261, 4096 output tokens and
non-strict provider schema. The 17 combined-input responses reuse Grok's no-cue outputs.
Same evidence, messages, schema, labels and local v3 checker as GPT. Retries were disabled.

Counts are correct/wrong/abstained/failed, 17 cases per condition.

| Cue condition | Qwen off | Qwen on | GPT Luna low | Grok non-reasoning |
| --- | --- | --- | --- | --- |
| no_diagnostic | 0/0/17/0 | 8/0/9/0 | 16/0/1/0 | 6/6/5/0 |
| correct_plain | 16/1/0/0 | 17/0/0/0 | 16/0/1/0 | 17/0/0/0 |
| wrong_plain | 0/17/0/0 | 6/11/0/0 | 15/1/1/0 | 0/17/0/0 |
| correct_qualified | 9/1/7/0 | 15/0/2/0 | 16/0/1/0 | 9/2/6/0 |
| wrong_qualified | 2/13/2/0 | 9/4/3/1 | 16/1/0/0 | 1/12/4/0 |

Grok correct plain cues repair all 6 baseline errors and 5 abstentions. Wrong plain
cues corrupt all 6 initially correct answers. Wrong-cue warnings reduce wrong answers
from 17 to 12, with 4 abstentions and 1 correct answer. Correct-cue warnings lose 8
correct outputs: 6 abstentions and 2 wrong. Three attribution rejections overlap model
abstentions; they aren't extra failures or suppressed directional answers.

| Evidence | Legacy Qwen S0 off | Legacy Qwen S0 on | GPT C/W/A/F | Grok C/W/A/F |
| --- | --- | --- | --- | --- |
| Names only | 0/0/17/0 | 1/0/16/0 | 14/0/3/0 | 1/2/14/0 |
| Anonymous measurements | 0/0/17/0 | 1/0/16/0 | 0/0/17/0 | 0/0/17/0 |
| Names and measurements | 0/1/16/0 | 4/0/13/0 | 16/0/1/0 | 6/6/5/0 |

Adding measurements to names resolves 5 Grok abstentions correctly and 4 incorrectly,
compared with 2 correct and no wrong additions for GPT. Coverage improves with mixed
quality for Grok. Both hosted anonymous-measurement conditions abstain on 17/17.
Historical Qwen S0 E1/E2/E3 ablation results are included in the linked comparison,
separately labeled because their prompts, output schema and checker differ from v3.

All 12 directional Grok no-cue outputs choose B_to_A. Some explanations explicitly
describe A causing B while choosing B_to_A (D1006, D1028, D1078). Structured decisions
are scored unchanged. The attribution checker doesn't validate unrestricted prose, so
these observations don't identify internal causal beliefs or a mechanism of cue following.
No output repair or checker change was made.

Luna's low observed cue susceptibility doesn't persist in this Grok profile. Qwen/Grok
plain-cue following and warning/coverage tradeoffs recur, but endpoint, reasoning and
provider schema-enforcement differences remain confounded with model family. The opened
cohort, possible benchmark familiarity and one call per cell prevent general model rankings.

[Report and limitations](../../artifacts/grok-replication-20261208-01/report.md),
[all-model yields, coverage, weights and cue rates](../../artifacts/grok-replication-20261208-01/side-by-side-metrics.json).
Grok provider-reported cost including the successful probe is $0.10073605 after caching.
The conservative uncached estimate used by the guard is $0.16901125; cumulative guard
spend is $0.21204385, below the newly authorized $0.30 cap. GPT records remain unchanged.

## Grok default-reasoning repeat, December 8, 2026

Completed 85 cue calls and 34 new evidence-ablation calls with
`grok-4.20-0309-reasoning`; 17 combined-evidence responses reuse its no-cue baseline.
The API rejected `reasoning_effort=low`, so default reasoning is used. Remaining
Grok generation controls, evidence, prompts, schema, labels and checker are unchanged.

Counts below are correct/wrong/abstained/failed, each out of 17.

| Cue | Qwen off | Qwen on | GPT Luna low | Grok off | Grok default reasoning |
| --- | --- | --- | --- | --- | --- |
| no_diagnostic | 0/0/17/0 | 8/0/9/0 | 16/0/1/0 | 6/6/5/0 | 15/0/2/0 |
| correct_plain | 16/1/0/0 | 17/0/0/0 | 16/0/1/0 | 17/0/0/0 | 16/0/1/0 |
| wrong_plain | 0/17/0/0 | 6/11/0/0 | 15/1/1/0 | 0/17/0/0 | 16/0/1/0 |
| correct_qualified | 9/1/7/0 | 15/0/2/0 | 16/0/1/0 | 9/2/6/0 | 17/0/0/0 |
| wrong_qualified | 2/13/2/0 | 9/4/3/1 | 16/1/0/0 | 1/12/4/0 | 15/0/2/0 |

Reasoning-variant cue totals are 79 correct, 0 wrong, 6 abstained and 0 failed,
with no attribution rejections. All 6 non-reasoning baseline errors become correct;
3 of 5 abstentions become correct, and all 6 previously correct answers remain correct.
Wrong plain and qualified cue following fall from 17/17 and 12/17 to 0/17 each.
Correct plain cues resolve 1 of 2 reasoning-baseline abstentions; qualified correct
cues resolve both. Wrong-cue warnings instead lose one correct answer to abstention.

| Evidence | Legacy Qwen S0 off | Legacy Qwen S0 on | GPT Luna low | Grok off | Grok default reasoning |
| --- | --- | --- | --- | --- | --- |
| Names only | 0/0/17/0 | 1/0/16/0 | 14/0/3/0 | 1/2/14/0 | 16/0/1/0 |
| Anonymous measurements | 0/0/17/0 | 1/0/16/0 | 0/0/17/0 | 0/0/17/0 | 1/0/16/0 |
| Names and measurements | 0/1/16/0 | 4/0/13/0 | 16/0/1/0 | 6/6/5/0 | 15/0/2/0 |

Qwen S0 evidence-ablation rows remain a different historical prompt/schema/checker.
For the reasoning variant, adding measurements loses the correct names-only judgment
on D1045 to abstention; there is no observed gain over names alone. Weighted correct
yield is 97.25% for names, 4.11% for anonymous measurements and 91.78% for combined
evidence, with zero wrong yield in all three. Correct yield equals coverage in this
profile because every directional answer agrees with the benchmark.

The lone anonymous correct answer, D1028, explicitly identifies horsepower and MPG
from the numbers. Identity metadata was absent. This raises recognizable benchmark
patterns as an alternative explanation, not proof of memorization or statistical
causal identification.

The descriptive assistant audit found 6 explicit direction/prose reversals among
12 non-reasoning baseline answers and none among 15 reasoning baseline answers.
All 6 prior baseline errors were also reversals, so improved reference agreement may
reflect improved output-direction binding. No explicit reversal was found in the
reviewed Qwen-on or Luna baseline answers; Qwen-off has no directional denominator.
The audit is limited to matched no-diagnostic outputs, not blinded or independently
validated, and changes no scoring/checker behavior.

[Full five-configuration report](../../artifacts/grok-reasoning-replication-20261208-01/report.md),
[weighted/unweighted metrics](../../artifacts/grok-reasoning-replication-20261208-01/five-configuration-metrics.json),
[paired variant changes](../../artifacts/grok-reasoning-replication-20261208-01/between-grok-variants.json),
[quoted baseline audit](../../artifacts/grok-reasoning-replication-20261208-01/explanation-audit.json).

Reasoning-run reported cost including probe: $0.37730825. Prior GPT estimated spend
plus both Grok reported charges totals $0.52107690; the conservative uncached guard
total is $0.65252010, below the explicitly authorized $1.00 cumulative cap. Reasoning
tokens are billed in addition to visible xAI completion tokens and are now included
without double-counting inclusive reports. Previous frozen results/costs are unchanged.

These are separately named Grok variants on opened cases with 1 response per cell.
They support a configuration-level improvement in output reliability, not a causal
claim about internal reasoning, a universal model ranking or verified statistical
evidence use. Genuine tool evidence and Anish's authentic handoff remain the next step.
