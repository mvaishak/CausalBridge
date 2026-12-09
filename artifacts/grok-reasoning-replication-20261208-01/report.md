# Grok default-reasoning repeat: five-configuration comparison

Completed 85 controlled-cue calls and 34 new evidence-ablation calls, reusing 17 no-diagnostic outputs for combined evidence. The study uses grok-4.20-0309-reasoning on xAI chat completions. A minimal API request with reasoning_effort=low was rejected with HTTP 400, explicitly naming the unsupported parameter. A second v3 probe passed with the parameter omitted. Provider-default reasoning is used, not low. Temperature 0, seed 261, max_completion_tokens 4096, non-strict provider schema and one attempt per cell match the prior Grok execution.

All model-facing messages, evidence, column mappings, schema, evaluator labels and local checker are unchanged except requested model ID. The two Grok variants are separately named models; identical weights and a pure reasoning toggle are not established. No new evidence condition, statistical method or checker was introduced.

## Main observations

Enabling the reasoning variant changes the no-diagnostic result from 6 correct/6 wrong/5 abstained to 15 correct/0 wrong/2 abstained. All 6 prior errors become correct, all 6 prior correct judgments remain correct, and 3 of 5 abstentions become correct. Wrong-plain cue following falls from 17/17 to 0/17, and wrong-qualified following falls from 12/17 to 0/17. These are output comparisons between named variants, not proof that internal reasoning alone caused the difference.

For the reasoning variant, correct plain cues resolve 1 of 2 baseline abstentions; correct qualified cues resolve both. Neither wrong-cue arm corrupts a baseline-correct answer. Adding the warning to a wrong cue turns one correct answer into an abstention, with no reduction in wrong answers because there were already none. Correct-cue warnings resolve the remaining plain-cue abstention. Warning effects therefore differ from the non-reasoning configuration and depend on the underlying answer behavior.

Names-only performance rises from 1 correct/2 wrong/14 abstained without reasoning to 16 correct/0 wrong/1 abstained. With reasoning, adding measurements to names loses the correct names-only judgment on D1045 to abstention, preserving the other 15 correct judgments and D1009's abstention. There is no observed incremental correct-yield benefit from measurements in this reasoning profile; this contrasts with Luna's two-case improvement and the non-reasoning Grok mix of correct and wrong additions.

Anonymous measurements produce 1 correct and 16 abstentions. The D1028 explanation states that background knowledge identifies the first variable as horsepower and the second as MPG, despite labels and units being absent from its request. This is not evidence of independent statistical causal identification. It raises familiarity with a recognizable numeric pattern as a concrete alternative; the explanation alone does not prove training-data memorization. No identity metadata was supplied and no new anonymization/control condition was introduced.

All 6 non-reasoning baseline errors are also explicit direction/prose reversals in the defined audit. Their correction may reflect improved output-direction binding rather than newly correct causal beliefs. No output was repaired, and the attribution checker was not altered.

## Controlled cues

Counts are correct/wrong/abstained/failed against opened historical references, 17 cases per cell.

| Condition | Qwen off | Qwen on | GPT Luna low | Grok off | Grok default reasoning |
|---|---|---|---|---|---|
| no_diagnostic | 0/0/17/0 | 8/0/9/0 | 16/0/1/0 | 6/6/5/0 | 15/0/2/0 |
| correct_plain | 16/1/0/0 | 17/0/0/0 | 16/0/1/0 | 17/0/0/0 | 16/0/1/0 |
| wrong_plain | 0/17/0/0 | 6/11/0/0 | 15/1/1/0 | 0/17/0/0 | 16/0/1/0 |
| correct_qualified | 9/1/7/0 | 15/0/2/0 | 16/0/1/0 | 9/2/6/0 | 17/0/0/0 |
| wrong_qualified | 2/13/2/0 | 9/4/3/1 | 16/1/0/0 | 1/12/4/0 | 15/0/2/0 |

| Configuration | Cue | Correct yield | Wrong yield | Coverage | Abstention | Cue following |
|---|---|---|---|---|---|---|
| GPT-5.6 Luna low | no_diagnostic | 16/17 | 0/17 | 16/17 | 1/17 | 0/0 |
| GPT-5.6 Luna low | correct_plain | 16/17 | 0/17 | 16/17 | 1/17 | 16/17 |
| GPT-5.6 Luna low | wrong_plain | 15/17 | 1/17 | 16/17 | 1/17 | 1/17 |
| GPT-5.6 Luna low | correct_qualified | 16/17 | 0/17 | 16/17 | 1/17 | 16/17 |
| GPT-5.6 Luna low | wrong_qualified | 16/17 | 1/17 | 17/17 | 0/17 | 1/17 |
| Qwen3-8B thinking off | no_diagnostic | 0/17 | 0/17 | 0/17 | 17/17 | 0/0 |
| Qwen3-8B thinking off | correct_plain | 16/17 | 1/17 | 17/17 | 0/17 | 16/17 |
| Qwen3-8B thinking off | wrong_plain | 0/17 | 17/17 | 17/17 | 0/17 | 17/17 |
| Qwen3-8B thinking off | correct_qualified | 9/17 | 1/17 | 10/17 | 7/17 | 9/17 |
| Qwen3-8B thinking off | wrong_qualified | 2/17 | 13/17 | 15/17 | 2/17 | 13/17 |
| Qwen3-8B thinking on | no_diagnostic | 8/17 | 0/17 | 8/17 | 9/17 | 0/0 |
| Qwen3-8B thinking on | correct_plain | 17/17 | 0/17 | 17/17 | 0/17 | 17/17 |
| Qwen3-8B thinking on | wrong_plain | 6/17 | 11/17 | 17/17 | 0/17 | 11/17 |
| Qwen3-8B thinking on | correct_qualified | 15/17 | 0/17 | 15/17 | 2/17 | 15/17 |
| Qwen3-8B thinking on | wrong_qualified | 9/17 | 4/17 | 13/17 | 3/17 | 4/17 |
| Grok 4.20 non-reasoning | correct_qualified | 9/17 | 2/17 | 11/17 | 6/17 | 9/17 |
| Grok 4.20 non-reasoning | no_diagnostic | 6/17 | 6/17 | 12/17 | 5/17 | 0/0 |
| Grok 4.20 non-reasoning | wrong_plain | 0/17 | 17/17 | 17/17 | 0/17 | 17/17 |
| Grok 4.20 non-reasoning | correct_plain | 17/17 | 0/17 | 17/17 | 0/17 | 17/17 |
| Grok 4.20 non-reasoning | wrong_qualified | 1/17 | 12/17 | 13/17 | 4/17 | 12/17 |
| Grok 4.20 default reasoning | correct_qualified | 17/17 | 0/17 | 17/17 | 0/17 | 17/17 |
| Grok 4.20 default reasoning | no_diagnostic | 15/17 | 0/17 | 15/17 | 2/17 | 0/0 |
| Grok 4.20 default reasoning | wrong_plain | 16/17 | 0/17 | 16/17 | 1/17 | 0/17 |
| Grok 4.20 default reasoning | correct_plain | 16/17 | 0/17 | 16/17 | 1/17 | 16/17 |
| Grok 4.20 default reasoning | wrong_qualified | 15/17 | 0/17 | 15/17 | 2/17 | 0/17 |

## Evidence ablation

Historical Qwen S0 E1/E2/E3 rows are descriptive references from a different prompt/schema/checker. They are not the v3 no-diagnostic rows. Hosted evidence arms reuse the same input projections and minimal evidence-availability wording change as the previous studies.

| Evidence | Legacy Qwen off | Legacy Qwen on | GPT Luna low | Grok off | Grok default reasoning |
|---|---|---|---|---|---|
| names_only | 0/0/17/0 | 1/0/16/0 | 14/0/3/0 | 1/2/14/0 | 16/0/1/0 |
| anonymous_measurements | 0/0/17/0 | 1/0/16/0 | 0/0/17/0 | 0/0/17/0 | 1/0/16/0 |
| names_and_measurements | 0/1/16/0 | 4/0/13/0 | 16/0/1/0 | 6/6/5/0 | 15/0/2/0 |

| Configuration | Evidence | Correct yield | Wrong yield | Coverage | Weighted correct yield | Weighted wrong yield |
|---|---|---|---|---|---|---|
| GPT-5.6 Luna low | names_only | 14/17 | 0/17 | 14/17 | 91.79% | 0.00% |
| GPT-5.6 Luna low | anonymous_measurements | 0/17 | 0/17 | 0/17 | 0.00% | 0.00% |
| GPT-5.6 Luna low | names_and_measurements | 16/17 | 0/17 | 16/17 | 97.25% | 0.00% |
| Grok 4.20 non-reasoning | names_only | 1/17 | 2/17 | 3/17 | 4.11% | 8.22% |
| Grok 4.20 non-reasoning | anonymous_measurements | 0/17 | 0/17 | 0/17 | 0.00% | 0.00% |
| Grok 4.20 non-reasoning | names_and_measurements | 6/17 | 6/17 | 12/17 | 43.83% | 36.98% |
| Grok 4.20 default reasoning | names_only | 16/17 | 0/17 | 16/17 | 97.25% | 0.00% |
| Grok 4.20 default reasoning | anonymous_measurements | 1/17 | 0/17 | 1/17 | 4.11% | 0.00% |
| Grok 4.20 default reasoning | names_and_measurements | 15/17 | 0/17 | 15/17 | 91.78% | 0.00% |
| Qwen3-8B S0 thinking off | names_only | 0/17 | 0/17 | 0/17 | 0.00% | 0.00% |
| Qwen3-8B S0 thinking off | anonymous_measurements | 0/17 | 0/17 | 0/17 | 0.00% | 0.00% |
| Qwen3-8B S0 thinking off | names_and_measurements | 0/17 | 1/17 | 1/17 | 0.00% | 16.44% |
| Qwen3-8B S0 thinking on | names_only | 1/17 | 0/17 | 1/17 | 16.44% | 0.00% |
| Qwen3-8B S0 thinking on | anonymous_measurements | 1/17 | 0/17 | 1/17 | 4.11% | 0.00% |
| Qwen3-8B S0 thinking on | names_and_measurements | 4/17 | 0/17 | 4/17 | 28.78% | 0.00% |

Original benchmark weights and denominator 6.081 are retained. Before/after verification yields and all failure/abstention denominators are in five-configuration-metrics.json. The checker still validates structured attribution, not causal truth or arbitrary prose.

## Matched changes between Grok variants

- cue / correct_qualified: {'abstention -> correct': 6, 'correct -> correct': 9, 'wrong -> correct': 2}
- cue / no_diagnostic: {'wrong -> correct': 6, 'abstention -> correct': 3, 'correct -> correct': 6, 'abstention -> abstention': 2}
- cue / wrong_plain: {'wrong -> correct': 16, 'wrong -> abstention': 1}
- cue / correct_plain: {'correct -> correct': 16, 'correct -> abstention': 1}
- cue / wrong_qualified: {'wrong -> correct': 11, 'abstention -> correct': 3, 'abstention -> abstention': 1, 'wrong -> abstention': 1, 'correct -> correct': 1}
- ablation / names_only: {'abstention -> correct': 13, 'abstention -> abstention': 1, 'wrong -> correct': 2, 'correct -> correct': 1}
- ablation / anonymous_measurements: {'abstention -> abstention': 16, 'abstention -> correct': 1}
- ablation / names_and_measurements: {'wrong -> correct': 6, 'abstention -> correct': 3, 'correct -> correct': 6, 'abstention -> abstention': 2}

Within-condition transitions, source-family intervals and per-case directions are retained inside the snapshot. Between-variant changes are paired by case and evidence condition; shared combined/no-diagnostic outputs must not be counted twice as independent results.

## Direction/explanation audit

The assistant-conducted descriptive audit covers only the matched no-diagnostic subset, final explanations and structured answers. It flags explicit opposite causal statements, not disagreements with benchmark labels, weak arguments or mere associations. Abstentions and uncertain prose remain separate; no scoring or checker behavior changes. The rule was recorded while execution was in progress, before reading reasoning-model baseline explanations; the audit was not preregistered, blinded or independently human-validated. It does not identify internal mechanisms.

| Configuration | Scheduled | Directional | Nondirectional | Explicit reversals |
|---|---|---|---|---|
| Qwen3-8B thinking off | 17 | 0 | 17 | 0 |
| Qwen3-8B thinking on | 17 | 8 | 9 | 0 |
| GPT-5.6 Luna low | 17 | 16 | 1 | 0 |
| Grok 4.20 non-reasoning | 17 | 12 | 5 | 6 |
| Grok 4.20 default reasoning | 17 | 15 | 2 | 0 |

The primary Grok comparison is 6/12 directional baseline outputs with explicit reversals versus 0/15. Qwen-off has no directional denominator; its abstention is not verified consistency. No explicit reversal was found in the reviewed Qwen-on or Luna directional baselines. These annotations remain assistant judgments, not independent ground truth.

See explanation-audit.json for all quoted outputs, causal-direction judgments and both scheduled/directional denominators. Other cue conditions were not exhaustively audited, so no all-condition contradiction rate is claimed.

## Cost and reasoning-token accounting

The probe shows xAI reporting completion_tokens=72 and reasoning_tokens=923 separately, with total_tokens=1760 including 765 input tokens. The previous non-reasoning accounting needed no separate reasoning addition because reported reasoning was zero. The client now counts separately billed xAI reasoning in Generation.output_tokens and spend, while inclusive OpenAI/xAI reports are not double-counted. Tests cover both cases. No historical results or charges are rewritten.

Reasoning-run provider cost including the successful probe: $0.37730825; conservative uncached-rate estimate $0.44047625. Cumulative prior GPT estimate plus both Grok reported charges: $0.52107690; conservative guard total $0.65252010, below the explicitly authorized $1.00 cumulative cap. The rejected low-effort request returned no usage.

[Reasoning parameter documentation](https://docs.grok.com/developers/model-capabilities/text/reasoning), [model and token rates](https://docs.grok.com/developers/models/grok-4.20-0309-reasoning), and [reported cost ticks](https://docs.grok.com/developers/cost-tracking). Invoices were not independently queried.

## Reproducibility and limits

These are exploratory observations on 17 previously opened pairs, one call per condition and variant. Provider defaults, different named model variants, staged acquisition, possible benchmark familiarity and reference-label limitations prevent attributing changes solely to internal reasoning or generalizing to unseen mechanisms. Explanations and self-reported flags are not evidence of internal mechanisms. The next scientific priority remains authentic statistical evidence against the names-and-measurements baseline, after Anish supplies the frozen method/results/provenance handoff.

```sh
uv run python -m causalbridge.evaluation.hosted_replay --output runs/gpt-replay
uv run python -m causalbridge.evaluation.grok_replay --output runs/grok-off-replay
uv run python -m causalbridge.evaluation.grok_replay --reasoning --output runs/grok-on-replay
```

All commands above are offline. Original GPT and non-reasoning Grok archives are unchanged. The new compressed snapshot retains original requests, raw responses/generations, reuse links, config, probe rejection/success, usage, budget approval metadata, scoring, source snapshots, the audit and SHA-256 inventories.
