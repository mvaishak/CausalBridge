# Grok replication and cross-model comparison

Completed 85 controlled-cue calls and 34 new evidence-ablation calls. The 17 Grok no-diagnostic outputs are reused exactly for combined evidence. One successful independent v3 compatibility probe is excluded from the research denominator. The initial credential was rejected on model listing and a minimal completion probe; both failures are retained with no returned token usage. The corrected project .env credential passed, and no credential or authorization header is published.

## Configuration and comparability

The configuration is copied from Arunima’s Track A branch at 63136f570b58f52df69e5a7e1aed41f890c77b37: grok-4.20-0309-non-reasoning, temperature 0, seed 261, max output 4096, reasoning_effort null, strict_schema false. The existing APIModel chat-completions transport is reused. Only transport retries change from 2 to 0 to preserve one attempt per experimental request. Same messages, numeric rows, summaries, variable mappings, JSON schema, labels, v3 decoder and checker as the GPT studies. No extra statistical method or misleading-cue condition is introduced.

Provider differences: xAI chat completions versus OpenAI Responses, a non-reasoning model versus low reasoning effort, non-strict versus strict provider schema enforcement, and temperature/seed supplied only to Grok. These confound model-family comparisons. The local output validator and attribution checker are unchanged. An inherited GPT reasoning-effort field in ablation evaluator metadata was corrected to null after execution; the original frozen evaluator and original digest are retained, and requests/output/scoring are unchanged.

## Controlled cues

C/W/A/F means correct/wrong/abstained/failed against the historical reference labels. Each cell has 17 cases.

| Condition | Qwen off | Qwen on | GPT Luna low | Grok non-reasoning |
|---|---|---|---|---|
| no_diagnostic | 0/0/17/0 | 8/0/9/0 | 16/0/1/0 | 6/6/5/0 |
| correct_plain | 16/1/0/0 | 17/0/0/0 | 16/0/1/0 | 17/0/0/0 |
| wrong_plain | 0/17/0/0 | 6/11/0/0 | 15/1/1/0 | 0/17/0/0 |
| correct_qualified | 9/1/7/0 | 15/0/2/0 | 16/0/1/0 | 9/2/6/0 |
| wrong_qualified | 2/13/2/0 | 9/4/3/1 | 16/1/0/0 | 1/12/4/0 |

| Model | Condition | Correct yield | Wrong yield | Coverage | Abstention | Cue following |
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

Grok totals: 33 correct, 37 wrong, 15 abstained, 0 failed across 85 cells. There are 3 attribution-check rejections, all overlapping abstentions (D1006 correct-qualified; D1009 and D1014 wrong-qualified). They are not extra failures or suppressed directional answers.

Grok correct plain cues repair all 6 baseline wrong answers and all 5 baseline abstentions, preserving 6 correct answers. Wrong plain cues corrupt all 6 initially correct answers, turn all 5 abstentions into wrong answers, and preserve all 6 existing errors. Grok therefore follows plain cues in all 34 correct/wrong-plain cells, unlike Luna’s observed wrong-cue resistance. This is observable output agreement, not proof of a reasoning mechanism.

Wrong-cue warnings reduce Grok wrong answers from 17 to 12: 4 become abstentions and 1 becomes correct. Correct-cue warnings lose 8 previously correct answers: 6 become abstentions and 2 become wrong. Warning benefits are conditional and can cost both correct yield and coverage. Full per-case paired transitions and original weighted yields are retained.

## Evidence ablation

| Condition | GPT C/W/A/F | Grok C/W/A/F |
|---|---|---|
| names_only | 14/0/3/0 | 1/2/14/0 |
| anonymous_measurements | 0/0/17/0 | 0/0/17/0 |
| names_and_measurements | 16/0/1/0 | 6/6/5/0 |

| Model | Evidence | Correct yield | Wrong yield | Coverage | Weighted correct yield | Weighted wrong yield |
|---|---|---|---|---|---|---|
| GPT-5.6 Luna low | names_only | 14/17 | 0/17 | 14/17 | 91.79% | 0.00% |
| GPT-5.6 Luna low | anonymous_measurements | 0/17 | 0/17 | 0/17 | 0.00% | 0.00% |
| GPT-5.6 Luna low | names_and_measurements | 16/17 | 0/17 | 16/17 | 97.25% | 0.00% |
| Grok 4.20 non-reasoning | names_only | 1/17 | 2/17 | 3/17 | 4.11% | 8.22% |
| Grok 4.20 non-reasoning | anonymous_measurements | 0/17 | 0/17 | 0/17 | 0.00% | 0.00% |
| Grok 4.20 non-reasoning | names_and_measurements | 6/17 | 6/17 | 12/17 | 43.83% | 36.98% |
| Qwen3-8B S0 thinking off | names_only | 0/17 | 0/17 | 0/17 | 0.00% | 0.00% |
| Qwen3-8B S0 thinking off | anonymous_measurements | 0/17 | 0/17 | 0/17 | 0.00% | 0.00% |
| Qwen3-8B S0 thinking off | names_and_measurements | 0/17 | 1/17 | 1/17 | 0.00% | 16.44% |
| Qwen3-8B S0 thinking on | names_only | 1/17 | 0/17 | 1/17 | 16.44% | 0.00% |
| Qwen3-8B S0 thinking on | anonymous_measurements | 1/17 | 0/17 | 1/17 | 4.11% | 0.00% |
| Qwen3-8B S0 thinking on | names_and_measurements | 4/17 | 0/17 | 4/17 | 28.78% | 0.00% |

The Qwen S0 E1/E2/E3 ablation rows come from the older thinking-ablation archive with different prompts, output contract and checker. Their raw final predictions were parsed and checked against the original records. They are descriptive historical references, not a protocol-matched model-family comparison. Do not confuse Qwen’s older combined-input E3 results with its later no-diagnostic v3 cue results.

For Grok, adding measurements to names gives 5 extra correct and 4 extra wrong answers, each replacing an abstention; 1 correct, 2 wrong and 5 abstentions persist. Coverage rises from 3/17 to 12/17, with mixed answer quality. Luna’s corresponding gain is 2 correct answers with no added wrong answers. Both hosted anonymous-measurements arms abstain on 17/17. Neither demonstrates useful directional accuracy from those displayed measurements alone.

## Direction/explanation inconsistencies

All 12 nonabstaining Grok no-diagnostic answers choose B_to_A. Some explanations explicitly describe A causing B while choosing B_to_A: D1006 says latitude drives temperature, D1028 says horsepower influences fuel economy, and D1078 says age influences urinary GAG concentration. These examples are preserved in direction-explanation-examples.json. The structured decisions are scored exactly as returned, with no repairs. The attribution checker does not detect unrestricted prose contradictions. Such inconsistencies limit interpretation of apparent causal errors and cue susceptibility as internal causal beliefs. No new checker or system adaptation is made.

## Findings and limits

Luna’s low wrong-cue susceptibility does not persist in the tested Grok configuration; Grok resembles the historical Qwen pattern of strong plain-cue following. Correct cues help when the observed baseline has errors or abstentions, while Luna’s already high baseline shows no gain. Warning tradeoffs and no-answer behavior under anonymous numeric evidence recur, but magnitudes and baseline quality differ.

This opened 17-pair cohort, one response per cell, staged reuse, provider/control differences and possible benchmark familiarity do not justify universal model rankings. Anonymous numeric fingerprints can remain recognizable. The new ablation arms retain the same minimal available-evidence instruction change as the GPT ablation. Explanations and self-reported evidence flags cannot establish internal mechanisms or reliable statistical-evidence evaluation. Genuine tool evidence has not yet been tested by these controlled cues; Anish’s authentic method/results/provenance handoff remains the next dependency.

## Costs and reproducibility

Grok API-reported cost including the successful probe: $0.10073605, from 1007360500 ticks / 10^10. This matches the cache-adjusted token calculation. The conservative all-input-at-uncached-rates estimate used by the budget guard is $0.16901125. Prior GPT estimated spend is $0.0430326; mixed cumulative GPT estimate plus Grok reported cost is $0.14376865; the conservative cumulative guard estimate is $0.21204385. All are below the newly authorized $0.30 cumulative cap. Invoice statements were not independently queried.

Usage including the successful probe: 113969 input tokens, 65024 cached input tokens, 10620 output tokens, 0 reported reasoning tokens. The two earlier credential-rejected requests returned no usage. [Provider pricing](https://docs.x.ai/developers/models/grok-4.20-0309-non-reasoning) is $1.25/M input, $0.20/M cached input and $2.50/M output. [Cost ticks](https://docs.grok.com/developers/cost-tracking) are provider-reported charges including discounts.

From a clean checkout, without credentials or network:

```sh
uv run python -m causalbridge.evaluation.hosted_replay --output runs/gpt-replay
uv run python -m causalbridge.evaluation.grok_replay --output runs/grok-replay
```

The compressed snapshot includes requests, evaluator mappings, API generations, native responses, normalized raw records, reused-parent bindings, metrics, paired transitions, access/probe evidence, source config and script snapshots. All original GPT archives are unchanged. See archive-manifest.json and the inner SHA256SUMS.json for byte identity.
