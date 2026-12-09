# Hosted evidence ablation: exploratory results

Completed 51 observations across 17 historical pairs and 3 evidence conditions. Names only and anonymous measurements use 34 new calls. Names plus measurements reuses the 17 original hosted no-diagnostic outputs after request and native-response verification. Model: OpenAI Responses gpt-5.6-luna, reasoning effort low, strict v3 schema, 4096 maximum output tokens. No diagnostics are supplied.

## Outcomes

| Evidence | Correct | Wrong | Abstained | Failed | Coverage | Correct yield | Wrong yield | Weighted correct yield | Weighted wrong yield | Weighted coverage |
|---|---|---|---|---|---|---|---|---|---|
| names_only | 14 | 0 | 3 | 0 | 82.35% | 82.35% | 0.00% | 91.79% | 0.00% | 91.79% |
| anonymous_measurements | 0 | 0 | 17 | 0 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| names_and_measurements | 16 | 0 | 1 | 0 | 94.12% | 94.12% | 0.00% | 97.25% | 0.00% | 97.25% |

Unweighted yields divide by all 17 scheduled cases. Weighted yields use the original benchmark weights and their actual sum, without renormalizing source families or treating repeated cells as independent cases. Full numerators, denominators, release-policy metrics and weighted abstention/failure yields are retained in metrics.json.

## Scientific observations

Names alone yield 14/17 correct answers. Adding the displayed measurements is associated with 2 additional correct answers (D1006 latitude/temperature and D1007 sunshine duration/altitude), both replacing abstentions. All 14 names-only correct answers remain correct; D1046 abstains in both named conditions. The correct-yield difference is +11.76 percentage points unweighted and +5.46 points with the original weights.

This is an observed incremental gain on this cohort. The existing source-family bootstrap gives a descriptive 95% interval of 0 to +25 percentage points for the unweighted correct-yield difference, including zero. The two gains are from the same DWD source family. One response per cell, staged acquisition and the minimal opening-instruction change limit attribution and generalization.

Removing names and units from the numeric inputs replaces all 16 combined-arm directional answers with abstentions. Removing measurements from named inputs loses only 2 of those answers. Thus semantic information accompanies most of the observed answer coverage, while the combined evidence has the highest yield in this sample. This is consistent with complementary contributions but does not identify an internal reasoning mechanism or establish reliable evaluation of causal statistical evidence. Anonymous numeric inputs can retain recognizable benchmark fingerprints.

No new wrong answers are observed in any arm. Zero wrong yield with anonymous measurements comes with zero answer coverage, so it does not demonstrate useful causal reliability. Combining names and measurements retains high observed coverage and correct yield here; whether a causal tool adds value beyond that baseline remains unresolved.

## Paired changes

- names_only to names_and_measurements: {'abstention -> correct': 2, 'correct -> correct': 14, 'abstention -> abstention': 1}
  - D1006: abstention to correct
  - D1007: abstention to correct
- anonymous_measurements to names_and_measurements: {'abstention -> correct': 16, 'abstention -> abstention': 1}
  - D1006: abstention to correct
  - D1007: abstention to correct
  - D1008: abstention to correct
  - D1009: abstention to correct
  - D1010: abstention to correct
  - D1014: abstention to correct
  - D1026: abstention to correct
  - D1028: abstention to correct
  - D1045: abstention to correct
  - D1052: abstention to correct
  - D1078: abstention to correct
  - D1083: abstention to correct
  - D1084: abstention to correct
  - D1089: abstention to correct
  - D1105: abstention to correct
  - D1107: abstention to correct
- names_only to anonymous_measurements: {'abstention -> abstention': 3, 'correct -> abstention': 14}
  - D1008: correct to abstention
  - D1009: correct to abstention
  - D1010: correct to abstention
  - D1014: correct to abstention
  - D1026: correct to abstention
  - D1028: correct to abstention
  - D1045: correct to abstention
  - D1052: correct to abstention
  - D1078: correct to abstention
  - D1083: correct to abstention
  - D1084: correct to abstention
  - D1089: correct to abstention
  - D1105: correct to abstention
  - D1107: correct to abstention

Intervals in paired-transitions.json resample original source groups using the existing analysis function and bootstrap settings. They describe this opened exploratory cohort and do not repair the lack of an untouched holdout.

## Evidence and instruction provenance

The new evidence is projected directly from the archived E1 names-only and E2 anonymous-numeric packages into the same four evidence fields used by v3: variable_labels, units, display_rows, summary. E1 sets rows and summary to null; E2 sets names and units to null. The existing column mapping, numeric display rows and summaries are preserved. Model-facing content excludes case ID, original pair ID, mapping hashes, source groups, titles, package identifiers, references and descriptions. Available units in these archived cases are retained only in the named arm. No new statistical method was computed.

The system opening for both new arms replaces “using the supplied names and measurements.” with “using the supplied evidence. Null evidence fields are unavailable.” The question, remaining system text, permission to abstain, decision semantics, evidence flags, output schema and checker remain unchanged. The reused combined arm retains its original opening. This small wording difference and staged acquisition limit a strict evidence-only causal interpretation. No case-specific tuning followed the saved D1028/D1046 inspection, which is retained in pre_execution_case_inspection.md and .json.

## Interpretation limits

These responses measure observable changes under available-information conditions, not internal reasoning mechanisms. Explanations and evidence flags cannot establish how the model reached its judgments. Benchmark examples and numeric fingerprints may have appeared in training, even when names and metadata are removed. Null fields also make evidence absence explicit.

All reference labels were previously examined. There is one response per case and condition, not independent replication of 51 cases. Measurements here mean the archived displayed rows and summaries, not a new causal estimator or all original data. Results do not establish reliable causal identification from statistical evidence. Names and domain knowledge remain legitimate components of a causal assistant, and the overarching question is how they complement statistical evidence while preserving coverage.

## Costs and saved records

34 new calls cost an estimated $0.0103096, including output reasoning tokens. Cumulative spend including the completed controlled-cue study and successful probe is $0.0430326, within $0.15. New usage: 21530 input and 5003 output tokens, including 2173 reasoning tokens. Reasoning tokens are already included in output cost. API token rates: $0.20/M input, $1.20/M output; invoice not independently queried.

Project .env overrides inherited credentials; no credential or authorization headers are saved. Records: plan/, raw/, records/, provider-native/, observations.json, metrics.json, paired-transitions.json, summary.json, cost-accounting.json, pre_execution_case_inspection.md/.json, verification.json and SHA256SUMS.json.
