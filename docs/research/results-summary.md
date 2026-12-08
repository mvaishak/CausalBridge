# Results summary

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
