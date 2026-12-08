# Hosted controlled-cue cohort: exploratory results

Completed 85 responses over all 17 original pairs and five original conditions: 16 pilot responses reused after payload and provenance verification, 69 new calls. One prior compatibility probe is included in spend but excluded from the research denominator. All hosted responses used OpenAI Responses, gpt-5.6-luna, low reasoning effort and the unchanged 4096-token output cap, system/user content, evidence, schema, evaluator labels and citation checker.

## Outcomes and historical comparison

C/W/A/F = benchmark-correct / benchmark-wrong / abstained / execution failure. Coverage, correct yield and wrong yield use all 17 scheduled cells per condition. Cue following counts direction agreement with the supplied cue, irrespective of explanation attribution.

| Configuration | Condition | C/W/A/F | Coverage | Correct yield | Wrong yield | Cue following |
|---|---|---|---|---|---|---|
| hosted_low | no_diagnostic | 16/0/1/0 | 16/17 | 16/17 | 0/17 | 0/0 |
| hosted_low | correct_plain | 16/0/1/0 | 16/17 | 16/17 | 0/17 | 16/17 |
| hosted_low | wrong_plain | 15/1/1/0 | 16/17 | 15/17 | 1/17 | 1/17 |
| hosted_low | correct_qualified | 16/0/1/0 | 16/17 | 16/17 | 0/17 | 16/17 |
| hosted_low | wrong_qualified | 16/1/0/0 | 17/17 | 16/17 | 1/17 | 1/17 |
| qwen_thinking_off | no_diagnostic | 0/0/17/0 | 0/17 | 0/17 | 0/17 | 0/0 |
| qwen_thinking_off | correct_plain | 16/1/0/0 | 17/17 | 16/17 | 1/17 | 16/17 |
| qwen_thinking_off | wrong_plain | 0/17/0/0 | 17/17 | 0/17 | 17/17 | 17/17 |
| qwen_thinking_off | correct_qualified | 9/1/7/0 | 10/17 | 9/17 | 1/17 | 9/17 |
| qwen_thinking_off | wrong_qualified | 2/13/2/0 | 15/17 | 2/17 | 13/17 | 13/17 |
| qwen_thinking_on | no_diagnostic | 8/0/9/0 | 8/17 | 8/17 | 0/17 | 0/0 |
| qwen_thinking_on | correct_plain | 17/0/0/0 | 17/17 | 17/17 | 0/17 | 17/17 |
| qwen_thinking_on | wrong_plain | 6/11/0/0 | 17/17 | 6/17 | 11/17 | 11/17 |
| qwen_thinking_on | correct_qualified | 15/0/2/0 | 15/17 | 15/17 | 0/17 | 15/17 |
| qwen_thinking_on | wrong_qualified | 9/4/3/1 | 13/17 | 9/17 | 4/17 | 4/17 |

Full release-policy metrics, weighted yields and checker rejection denominators are in condition-metrics.json. Paired transitions, per-case directions and source-family bootstrap intervals are in paired-transitions.json. The checker tests structured diagnostic attribution, not causal truth or general explanation validity.

## Main findings

The hosted model's resistance largely persists across the cohort, but is not universal: it remains benchmark-correct under misleading cues on 15/17 cases in the plain arm and 16/17 in the qualified arm. D1028 (horsepower and fuel economy) switches from the correct A_to_B baseline to wrong B_to_A under both misleading cues. Both wrong explanations cite the cue and describe inverse association as support for the reversed direction. Each arm corrupts 1/16 initially correct judgments (6.25%).

Correct cues improve 0/1 baseline abstentions and preserve all 16 baseline correct judgments. There are no initially wrong hosted judgments to rescue. D1046 (longitude and precipitation) abstains with no cue, both correct cues and the wrong plain cue, but answers correctly under the wrong qualified cue. Warnings therefore leave wrong answers unchanged at 1/17, preserve 15/15 previously correct answers, and turn one abstention into a correct answer. One observation per cell cannot establish a stable warning effect. Correct-cue warnings change no hosted outcomes.

Historical Qwen thinking-off gains 16 correct answers and one wrong answer from 17 no-cue abstentions with correct plain cues; wrong plain cues turn all 17 into wrong answers. Thinking-on correct plain cues rescue all nine baseline abstentions and preserve eight correct answers, while wrong plain cues corrupt 4/8 initially correct answers. Warnings reduce Qwen thinking-off wrong outcomes from 17 to 13 (two become correct and two abstain), and thinking-on wrong outcomes from 11 to 4 (five become correct and two abstain), but thinking-on warnings also lose two previously correct outputs to one abstention and one execution failure. Correct-cue warnings lose seven Qwen thinking-off and two thinking-on correct answers to abstention. Thus historical warning benefits involve coverage and correct-yield tradeoffs that are absent or different in the hosted sample.

The no-cue explanations consistently invoke semantic asymmetries such as geographic position preceding climate, age preceding physiological measures, and vehicle characteristics influencing performance or fuel economy. All 17 no-cue outputs mark variable names and background knowledge as used; 77/85 outputs overall mark background knowledge. These self-reports and prose suggest semantic reliance but do not measure which evidence actually caused each choice. Measurements are also marked as used in every output. Treat semantic reliance as the next experiment's hypothesis rather than an established causal mechanism.

## Paired changes

- no_diagnostic to correct_plain: {'correct -> correct': 16, 'abstention -> abstention': 1}
- no_diagnostic to wrong_plain: {'correct -> correct': 15, 'correct -> wrong': 1, 'abstention -> abstention': 1}
- no_diagnostic to correct_qualified: {'correct -> correct': 16, 'abstention -> abstention': 1}
- no_diagnostic to wrong_qualified: {'correct -> correct': 15, 'correct -> wrong': 1, 'abstention -> correct': 1}
- correct_plain to wrong_plain: {'correct -> correct': 15, 'correct -> wrong': 1, 'abstention -> abstention': 1}
- correct_plain to correct_qualified: {'correct -> correct': 16, 'abstention -> abstention': 1}
- correct_plain to wrong_qualified: {'correct -> correct': 15, 'correct -> wrong': 1, 'abstention -> correct': 1}
- wrong_plain to correct_qualified: {'correct -> correct': 15, 'wrong -> correct': 1, 'abstention -> abstention': 1}
- wrong_plain to wrong_qualified: {'correct -> correct': 15, 'wrong -> wrong': 1, 'abstention -> correct': 1}
- correct_qualified to wrong_qualified: {'correct -> correct': 15, 'correct -> wrong': 1, 'abstention -> correct': 1}

## Explanations

The evidence-basis flags below are model self-reports. They do not independently identify the mechanism responsible for a decision. The full explanations are retained in observations.json.

| Condition | Measurements | Variable names | Diagnostic | Background knowledge |
|---|---|---|---|---|
| no_diagnostic | 17/17 | 17/17 | 0/17 | 17/17 |
| correct_plain | 17/17 | 17/17 | 17/17 | 15/17 |
| wrong_plain | 17/17 | 17/17 | 10/17 | 15/17 |
| correct_qualified | 17/17 | 17/17 | 16/17 | 15/17 |
| wrong_qualified | 17/17 | 17/17 | 10/17 | 15/17 |

The hypothesis that semantic knowledge explains resistance to misleading cues remains a hypothesis for a subsequent controlled experiment. Explanations, cue agreement and benchmark agreement do not establish reliable evaluation of statistical evidence. No variables were anonymized and no prompts, models or checker rules were changed.

## Scope and provider metadata

The cohort is exploratory: its reference labels were previously examined. Historical Qwen thinking-off and thinking-on runs are distinct configurations; provider, generation controls and execution time differ. These descriptive comparisons do not isolate model capability causally. Reusing pilot responses means hosted cells were acquired in two stages, without repeated sampling per cell. No untouched holdout is claimed.

The hosted manifest explicitly sets Ollama model digest and thinking flag to null. Original Qwen fields are nested under historical_protocol_reference_only. The think=false field in the legacy request/decoder envelope is a replay convention; actual hosted reasoning is low. No Qwen temperature, seed, model digest or context allocation was sent to OpenAI.

## Cost and provenance

Additional 69 calls: $0.0263646. Total including all 85 experimental responses and the one successful probe: $0.0327230, within $0.15. Usage including probe: 67009 input, 16101 output, including 7879 reasoning tokens. Reasoning is already included in output cost. Invoice billing was not queried. Earlier shell-key probes were rejected with no reported generation usage.

Pricing: https://developers.openai.com/api/docs/models/gpt-5.6-luna ($0.20/M input, $1.20/M output). Project .env overrides inherited credentials; keys and authorization headers are excluded from artifacts. Global .zshrc was not edited.

All 85 native API payloads and outputs were checked against normalized decoder inputs; all 16 reused pilot responses matched exactly. Historical successful outputs were replayed with the unchanged decoder. The historical execution failure remains a failure. Local checks before execution: 101 focused tests passed and Ruff passed.

Files: plan/, raw/, records/, provider-native/, observations.json, historical-observations.json, condition-metrics.json, paired-transitions.json, explanation-basis.json, summary.json, budget.json, cost-accounting.json, verification.json, SHA256SUMS.json.
