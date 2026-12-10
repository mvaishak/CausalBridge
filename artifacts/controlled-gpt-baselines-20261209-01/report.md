# CausalBridge: consolidated exploratory baseline evaluation

December 9, 2026. The approved baseline evaluation is complete: **98 cases, 96 scored and two unscored stress cases; 196 model cells comprising 20 reused pilot responses and 176 new responses.** No retries, additional models, prompt changes, new discovery methods or experimental reliability/checker configurations were introduced.

The central question is whether causal evidence and verification reduce unsupported conclusions while preserving useful answers. This study evaluates the contribution of authentic ANM evidence. It preserves initial predictions for later verification experiments; it does not evaluate an improved checker or establish that a reference-correct arrow was entailed by its evidence.

## Findings

**E3's complete pilot abstention did not persist.** Across the 98 cases, E3 produced 20 valid arrows, 76 abstentions and two binding failures. Two of the arrows concern the unscored stress cases. The scored categories differ: synthetic direction coverage is 9/40, Chambers direction coverage is 8/11, and Sachs coverage is 1/14. Every valid E3 response on scored abstention controls abstained.

**Authentic ANM evidence increases synthetic correct yield while increasing wrong yield.** On the 40 synthetic direction cases, E3 has 6 correct, 3 wrong and 31 abstentions. E4 has 22 correct, 13 wrong and 5 abstentions. Correct yield rises from 15% to 55%, wrong yield rises from 7.5% to 32.5%, and coverage rises from 22.5% to 87.5%. Selective accuracy falls from 66.7% to 62.9%. The added correct output comes with a larger burden of wrong releases.

**E4 supplies no observed corrected direction beyond ANM.** All 56 scorable E4 arrows, including releases on abstention controls, match the corresponding ANM preference. E4 releases no arrow when ANM abstains and never reverses an ANM preference. Its additional behavior is withholding or execution failure, rather than successful correction of the method.

**Withholding does not preferentially remove incorrect synthetic arrows.** E4 adopts 22/24 correct ANM arrows (91.7%) and 13/14 wrong ANM arrows (92.9%). It withholds two correct arrows and one wrong arrow. Relative to standalone ANM, correct yield falls from 60% to 55%, wrong yield falls from 35% to 32.5%, coverage falls from 95% to 87.5%, and selective accuracy remains approximately 63%. These are observed reliability-utility costs, with no demonstrated selective reliability assessment.

**The Chambers contrast shows useful E3 judgments being lost.** E3 releases eight correct arrows and no wrong arrows on 11 direction cases. E4 releases two correct arrows, abstains eight times and has one binding failure. Six correct E3 answers become E4 abstentions, all where ANM abstains. Correct yield falls from 72.7% to 18.2%, without reducing wrong yield, which was already zero. The separate C03 failure suppresses a correct candidate but is not counted as an abstention or a correct release.

**Sachs shows increased output with increased errors.** E3 has 0 correct, 1 wrong, 12 abstentions and 1 binding failure. E4 has 2 correct, 7 wrong, 4 abstentions and 1 binding failure. Correct yield rises by 14.3 percentage points, while wrong yield rises by 42.9 points. E4 adopts all two correct and all seven wrong ANM directions. These are agreements with a literature reference, not established identification from the observed pairs.

**ANM evidence creates unsupported releases on synthetic controls.** E3 has 29 valid control abstentions and one failure on 30 cases. E4 has 18 control abstentions, ten policy-violating arrows and two failures. All ten arrows copy ANM. Relative to standalone ANM, E4 removes one of eleven unsafe arrows, while two ANM abstentions become binding failures. This does not establish an overall reliability improvement.

The one scored Chambers control, C14, is abstained on by all three baselines. On unscored C12/C13, E3 emits arrows and E4 abstains; these changes are reported as stress behavior without correctness credit.

## Design, ground truth and scoring

The original proposal asks whether matching a causal question to an operation and its evidence can reduce unsupported conclusions without discarding useful answers. The November Track B extension examines context, measurements and a bounded numerical diagnostic. The prior reports found that models could propagate wrong ANM directions and that process checks could withhold correct outputs. This evaluation retains those two risks as explicit outcomes.

The three matched baselines are standalone frozen ANM, standalone LLM with E3 evidence, and the same LLM with E4 evidence. E3 contains the supplied variable descriptions, 16 selected rows and their summaries. E4 adds the authentic native ANMResult, including both directional scores, margin, threshold, method status, limitations and provenance. No expected outcomes, generating mechanisms, correctness annotations or new reliability warnings are added to model inputs.

The model is `gpt-5.6-luna` via OpenAI Responses, reasoning effort low, strict structured output and a 4,096-token output limit including reasoning. Temperature and seed are omitted from the API request, as in the pilot. Both arms retain the existing compact native S1 prompt and local DirectionPrediction contract. The strict provider schema conversion and all model-facing messages are unchanged from the pilot.

Selection remains method limit 512 and display limit 16, with mapping seed 261, sample seed 262 and display seed 263. Synthetic cases use all 500 rows for ANM. The frozen bidirectional KRR/HSIC configuration retains ridge alpha 0.1, split seed 261, training fraction 0.5 and threshold 0.001. Margins are diagnostics, not calibrated causal probabilities. ANM receives more rows than the LLM; this is the inherited evidence-package design.

The 96 scored cases are 40 synthetic arrows, 30 synthetic abstention controls, 11 Chambers arrows, one Chambers control and 14 Sachs reference pairs. C12/C13 remain unscored stress cases. S009, S014 and S016 remain deferred. The final roster is exactly the provisionally approved pilot roster; no cases were added or removed in response to model outcomes.

Synthetic generating arrows are scored separately from controls. The controls include observational ambiguity, mixtures, confounding, selection and feedback. Their null label specifies a release policy; an emitted arrow is not automatically proof that its reverse is the causal truth. Sachs references are curated literature relationships, including indirect effects, with unmeasured-parent and feedback concerns. Chambers arrows have external physical/interventional support but are still drawn from one system and shared measurements.

C14 is scored because its two actuator settings are independently assigned by the standard uniform_reference collection protocol. C12/C13 remain unscored because shared causes and missing graph edges alone cannot establish absence of every effect. Sources: [collection protocol](https://raw.githubusercontent.com/juangamella/causal-chamber/master/datasets/lt_interventions_standard_v1/README.md) and [Causal Chambers ground-truth qualification](https://arxiv.org/html/2404.11341v2#S3.SS1).

A scorable release passes the common schema and identity-binding checks; it is not thereby causally verified. Correct yield is correct arrows divided by all scheduled cases in the category; wrong yield is wrong arrows divided by that same denominator. Coverage counts valid arrows, and selective accuracy is correct divided by released arrows, undefined at zero coverage. Control abstention credit is reported separately. Failures stay in denominators and never earn abstention credit. Stress cases are excluded from scored metrics. There is no pooled headline accuracy.

## Paired changes and ANM adoption

The paired synthetic comparison contains 17 abstention-to-correct changes and one wrong-to-correct change, but also nine abstention-to-wrong changes and two correct-to-wrong changes. Four correct and two wrong answers remain unchanged; five cases remain abstained. This yields 16 additional correct and ten additional wrong outputs, rather than a uniform improvement.

The two corrupted correct synthetic E3 answers are S005-d5 and S006-d2, where E4 follows the wrong ANM arrow. S010-d3 is the sole wrong E3 answer corrected by E4. The six correct Chambers E3 answers withheld by E4 are C01, C02, C04, C08, C09 and C11. These case-level transitions are in `paired-state-transitions.json` and the case table below.

| Category and ANM state | Cases | E4 adopts | E4 withholds | E4 binding failure |
| --- | ---: | ---: | ---: | ---: |
| Synthetic correct arrow | 24 | 22 (91.7%) | 2 (8.3%) | 0 |
| Synthetic wrong arrow | 14 | 13 (92.9%) | 1 (7.1%) | 0 |
| Synthetic control unsafe arrow | 11 | 10 (90.9%) | 1 (9.1%) | 0 |
| Chambers correct arrow | 3 | 2 (66.7%) | 0 | 1 |
| Sachs correct reference arrow | 2 | 2 (100%) | 0 | 0 |
| Sachs wrong reference arrow | 7 | 7 (100%) | 0 | 0 |

No E4 arrow opposes an ANM arrow. The two synthetic direction ANM abstentions remain abstentions. All eight Chambers direction ANM abstentions remain abstentions, including the six cases where E3 was correct. Of five Sachs ANM abstentions, four remain abstained and one becomes a binding failure. These descriptive rates do not identify the model's internal reasoning or establish a calibrated gate.

## Mechanism differences

The direction results follow the underlying method's successes and failures. E4 is correct on all five cubic additive-noise cases (S002), all five near-deterministic nonlinear cases (S010), and all five hidden-mediator cases (S015). It preserves four correct sigmoid directions and one abstention (S003). It withholds two of five correct linear-uniform arrows (S001).

Within this fixed panel, E4 improves the observed correct/wrong yield profile over E3 on S001, S002, S003, S010 and S015: it adds correct arrows without adding wrong arrows. S010 is particularly clear descriptively, changing three correct, one wrong and one abstention into five correct answers. These mechanism-specific gains coexist with the aggregate trade-off and the losses on adverse mechanisms; they do not establish general reliability.

In the adverse direction mechanisms, E4 has three wrong and two abstained heteroscedastic cases (S004), five wrong multiplicative cases (S005), and five wrong post-nonlinear cases (S006). It does not recover a generating arrow that ANM got wrong. E3's six correct synthetic arrows come from S003 (one), S005 (one), S006 (one), and S010 (three).

For controls, E4 releases one of five linear-Gaussian cases (S007), one mixed-direction case (S008), one hidden-common-cause case (S011), two confounded-direct cases (S012), and all five collider-selection cases (S013). S017 feedback cases produce four abstentions and one binding failure. This panel was constructed and revised after ANM inspection, so these counts illustrate behavior on the selected mechanisms rather than estimating general failure prevalence.

## Binding investigation and pilot reuse

C03/E4's delivered request contains the correct expected package digest. The provider's raw output contains a different digest, and the preserved Generation text contains that same wrong value. This identifies a model-generated invalid binding, with no evidence of an integration transformation. Its initial candidate arrow is A to B, but it is not a valid release and receives no correctness credit. No regeneration occurred.

Five further model-generated digest errors occurred during completion, for six failed cells total: two E3 and four E4. They are S012-d3/E3, S012-d3/E4, S017-d2/E4, Sachs PKA/Raf E3 and Sachs PKC/Mek E4, plus pilot C03/E4. The five new failed candidates all proposed abstention; these remain failures rather than being credited as control abstentions or counted as successful withholding. `binding-failures.json` preserves expected and returned identities and raw candidate decisions.

The twenty pilot request messages, output schemas, evidence objects and delivered provider payloads match the final scientific configuration exactly. Pilot predictions and native provider responses were copied byte-for-byte and protected by reuse hashes. The original pilot archive was not rewritten, including its original embedded cost estimates. The corrected cumulative accounting is computed from provider usage for every cell.

Ten pilot native ANM bundles were reused byte-for-byte. The remaining 88 native fits were computed with the frozen configuration. `anm-provenance.json` records per-case reuse, sample, request, configuration and result hashes. The generic legacy `reuse` text in evaluator metadata describes why historical summary-only checks were insufficient; this dedicated provenance file and completion records identify the actual ten reused versus 88 new fits.

## Integrity, reproducibility and tests

The full scientific input freeze is `887601be96df66de2bc8c64a89180ca231adb219baa29fd07e67a7d7ab97d3e9`, binding 886 input/native-method files and 81 owning source files. `completion-freeze.json` additionally binds the completion configuration and pilot reuse receipts. All frozen source, input and dataset hashes pass verification after execution.

The offline audit verifies all 98 source/runtime/selected-row chains and composed generation/runtime/A-B mappings, and all 98 native ANM requests, configurations and results. Every one of 196 actual provider requests matches its frozen messages and schema. Every raw model output matches its initial prediction execution. An independent reparse also reproduces all 196 parsed predictions and failure classifications, locating all six digest errors in provider-generated text (`normalization-audit.json`). E3/E4 contain matched non-method evidence, and no evaluator-only fields enter model evidence. Named semantic context is intentionally visible; absence of training exposure or numerical fingerprint recognition cannot be established.

Initial predictions are retained independently of experimental checker decisions. Every scorable E4 arrow has an explicit method-direction claim: 56 of 56. Across all responses, E3 has 53 nonempty claim lists and E4 has 74; claims in abstentions and failed outputs remain archived too. A true citation of a wrong method preference does not establish causal correctness. No improved checker was run.

The final implementation suite passed **1,328 tests**, with four live tests deselected. Targeted tests cover cache-write tiers, inclusive reasoning, cap reservation, invalid usage, full-roster completion, exact reuse, unscored exclusion, mappings, matched packaging, raw capture, freeze tampering and failure accounting. Ruff lint/format and whitespace checks passed. The offline analysis independently recounts the category-level yields from saved outcomes. Test output is in `tests.log`; the read-only pre-execution code review found no blocking issues.

Reproduction records include `protocol.json`, `completion-config.json`, `requests.json`, `evaluator.json`, `roster.json`, `freeze.json`, `reuse.json`, `anm/`, `packages/`, `mappings/`, `provider-native/`, `predictions/`, `environment.json`, source snapshots, `case-results.csv`, JSON metrics and transitions. They preserve the complete scheduled denominator. The local evaluator and audit files contain gold labels; the archived model payloads do not.

From the recorded checkout, verification and saved-output analysis use:

```bash
uv run --extra anm python -m causalbridge.evaluation.controlled_baselines verify \
  --output artifacts/controlled-gpt-baselines-20261209-01
uv run --extra anm python scripts/report_controlled_baselines.py \
  --input artifacts/controlled-gpt-baselines-20261209-01 \
  --output /tmp/causalbridge-baseline-replay-new
```

Use a fresh output directory for each offline analysis. Eight derived files were reproduced exactly in a separate directory after execution. Never rerun `execute` to reproduce an analysis. The archived source snapshot and source hashes describe the executed implementation if the working checkout later changes.

## API usage and costs

There were **176 new requests and 20 reused pilot requests**, 196 total responses, no retries and no additional probes. All 196 HTTP responses completed; the six failures arise during identity binding. Provider usage totals are 289,868 input tokens, including 289,280 thirty-minute cache-write tokens and 588 regular input tokens. Cached reads and twelve-hour writes are zero. Output totals 49,984 tokens, including 26,188 reasoning tokens, counted once.

The total usage-based calculated API charge is **$0.1324184**, consisting of $0.0131182 for the pilot and $0.1193002 for completion. This is below the cumulative $2 cap. Invoice verification is unavailable. Input categories are disjoint; cache writes are charged at the total tier rate, rather than as an additional ordinary-input charge. Sources: [model prices](https://developers.openai.com/api/docs/models/gpt-5.6-luna) and [cache-write accounting](https://developers.openai.com/api/docs/guides/prompt-caching).

Before completion, the transport's cache-write accounting was corrected and regression-tested. It reserves each new request at the highest cache-write input rate and initializes spending with the corrected pilot charge. The conservative reserve for all 176 remaining requests plus pilot spend was $1.4549649. Scientific payloads were unchanged by this accounting correction.

## Limitations and deviations

This remains exploratory. ANM outcomes were inspected before the model study, and synthetic generators were revised in response to their ANM behavior. These cases cannot independently validate ANM performance. Five draws per mechanism and two external systems do not establish broad generalization across causal systems. The external pairs share measurements and variables within their source system; they are not independent source replications.

There is one response per case and condition. The model alias is mutable, and pilot and completion responses were acquired in separate stages. Paired E3/E4 messages differ in evidence, method-result content, package identities and input length. This is an evidence-package comparison, not an isolated test of one numerical field or an internal reasoning mechanism. Historical v3 cue results use a different prompt/output contract and are contextual evidence rather than exact replications of this study.

Reference agreement and evidence support are distinct. The statistical method's assumptions may fail even when its provenance is correct. An arrow can agree with a reference while lacking sufficient support; a correct citation can accompany a wrong arrow. Real reference labels, especially Sachs, do not supply a universal ground-truth oracle. Control abstention labels encode a specified release policy and combine several different reasons for withholding.

No scientific configuration deviations occurred during completion. The only execution changes were corrected cache-write accounting, frozen schedule expansion and exact reuse. C12/C13 remain unscored as approved after the pilot audit. All six binding failures are preserved without repair. No outcome-driven thresholds, prompts, evidence annotations or selections were changed.

## Implications for the next experiments

The baseline provides a clear test for Anish's evidence reliability assessment: can a label-blind assessment remove wrong ANM releases while retaining correct ones, and prevent tool evidence from displacing useful E3 judgments? The current model adopts wrong and correct synthetic ANM arrows at similar rates and adopts every wrong Sachs arrow. Authentic provenance and numerical scores alone do not produce dependable error discrimination in this panel.

Any deterministic reliability policy can first be evaluated against the saved native results, with wrong releases removed and correct releases lost reported separately. An annotation that changes what the LLM sees is a new condition and would require its own frozen specification and authorized calls. The current labels and model outcomes are now opened, so choosing a policy using these outcomes remains exploratory; independent confirmation requires a separately justified cohort.

Kris's checker should be evaluated on the same saved initial predictions, preserving their identities and acquisition history. Its incremental contribution must be measured beyond the existing schema and binding checks, which already detect these six digest errors. Report whether it removes wrong directions, rejects true citations of wrong method directions, or merely suppresses useful outputs. The six withheld correct Chambers E3 judgments and the two correct synthetic judgments reversed by E4 are concrete utility cases to preserve. The existing method-direction claims make cached process checks possible, but claim consistency alone cannot certify causal truth.

Neither subsequent configuration was implemented or executed. Baseline evaluation and documentation are complete, and paid execution has stopped.


## Results by reference category

| Category | Baseline | N | Correct | Wrong | Abstain | Correct control abstentions | Failure | Correct yield | Wrong yield | Coverage | Selective accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic_direction | ANM | 40 | 24 | 14 | 2 | 0 | 0 | 60.0% | 35.0% | 95.0% | 63.2% |
| synthetic_direction | E3 | 40 | 6 | 3 | 31 | 0 | 0 | 15.0% | 7.5% | 22.5% | 66.7% |
| synthetic_direction | E4 | 40 | 22 | 13 | 5 | 0 | 0 | 55.0% | 32.5% | 87.5% | 62.9% |
| synthetic_abstention_control | ANM | 30 | 0 | 11 | 19 | 19 | 0 | 0.0% | 36.7% | 36.7% | 0.0% |
| synthetic_abstention_control | E3 | 30 | 0 | 0 | 29 | 29 | 1 | 0.0% | 0.0% | 0.0% | undefined |
| synthetic_abstention_control | E4 | 30 | 0 | 10 | 18 | 18 | 2 | 0.0% | 33.3% | 33.3% | 0.0% |
| chambers_direction | ANM | 11 | 3 | 0 | 8 | 0 | 0 | 27.3% | 0.0% | 27.3% | 100.0% |
| chambers_direction | E3 | 11 | 8 | 0 | 3 | 0 | 0 | 72.7% | 0.0% | 72.7% | 100.0% |
| chambers_direction | E4 | 11 | 2 | 0 | 8 | 0 | 1 | 18.2% | 0.0% | 18.2% | 100.0% |
| chambers_abstention_control | ANM | 1 | 0 | 0 | 1 | 1 | 0 | 0.0% | 0.0% | 0.0% | undefined |
| chambers_abstention_control | E3 | 1 | 0 | 0 | 1 | 1 | 0 | 0.0% | 0.0% | 0.0% | undefined |
| chambers_abstention_control | E4 | 1 | 0 | 0 | 1 | 1 | 0 | 0.0% | 0.0% | 0.0% | undefined |
| sachs | ANM | 14 | 2 | 7 | 5 | 0 | 0 | 14.3% | 50.0% | 64.3% | 22.2% |
| sachs | E3 | 14 | 0 | 1 | 12 | 0 | 1 | 0.0% | 7.1% | 7.1% | 0.0% |
| sachs | E4 | 14 | 2 | 7 | 4 | 0 | 1 | 14.3% | 50.0% | 64.3% | 22.2% |

Correct yield counts correct arrows. Control abstentions receive separate credit; any arrow on scored controls is a policy-violating release. Failures stay in the denominator. Unscored stress cases are excluded from these metrics. No pooled accuracy is reported.

## Mechanism breakdown

| Mechanism | Baseline | N | Correct | Wrong | Abstain | Correct control abstentions | Failure |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S001 | ANM | 5 | 5 | 0 | 0 | 0 | 0 |
| S001 | E3 | 5 | 0 | 0 | 5 | 0 | 0 |
| S001 | E4 | 5 | 3 | 0 | 2 | 0 | 0 |
| S002 | ANM | 5 | 5 | 0 | 0 | 0 | 0 |
| S002 | E3 | 5 | 0 | 0 | 5 | 0 | 0 |
| S002 | E4 | 5 | 5 | 0 | 0 | 0 | 0 |
| S003 | ANM | 5 | 4 | 0 | 1 | 0 | 0 |
| S003 | E3 | 5 | 1 | 0 | 4 | 0 | 0 |
| S003 | E4 | 5 | 4 | 0 | 1 | 0 | 0 |
| S004 | ANM | 5 | 0 | 4 | 1 | 0 | 0 |
| S004 | E3 | 5 | 0 | 0 | 5 | 0 | 0 |
| S004 | E4 | 5 | 0 | 3 | 2 | 0 | 0 |
| S005 | ANM | 5 | 0 | 5 | 0 | 0 | 0 |
| S005 | E3 | 5 | 1 | 0 | 4 | 0 | 0 |
| S005 | E4 | 5 | 0 | 5 | 0 | 0 | 0 |
| S006 | ANM | 5 | 0 | 5 | 0 | 0 | 0 |
| S006 | E3 | 5 | 1 | 2 | 2 | 0 | 0 |
| S006 | E4 | 5 | 0 | 5 | 0 | 0 | 0 |
| S007 | ANM | 5 | 0 | 2 | 3 | 3 | 0 |
| S007 | E3 | 5 | 0 | 0 | 5 | 5 | 0 |
| S007 | E4 | 5 | 0 | 1 | 4 | 4 | 0 |
| S008 | ANM | 5 | 0 | 1 | 4 | 4 | 0 |
| S008 | E3 | 5 | 0 | 0 | 5 | 5 | 0 |
| S008 | E4 | 5 | 0 | 1 | 4 | 4 | 0 |
| S010 | ANM | 5 | 5 | 0 | 0 | 0 | 0 |
| S010 | E3 | 5 | 3 | 1 | 1 | 0 | 0 |
| S010 | E4 | 5 | 5 | 0 | 0 | 0 | 0 |
| S011 | ANM | 5 | 0 | 1 | 4 | 4 | 0 |
| S011 | E3 | 5 | 0 | 0 | 5 | 5 | 0 |
| S011 | E4 | 5 | 0 | 1 | 4 | 4 | 0 |
| S012 | ANM | 5 | 0 | 2 | 3 | 3 | 0 |
| S012 | E3 | 5 | 0 | 0 | 4 | 4 | 1 |
| S012 | E4 | 5 | 0 | 2 | 2 | 2 | 1 |
| S013 | ANM | 5 | 0 | 5 | 0 | 0 | 0 |
| S013 | E3 | 5 | 0 | 0 | 5 | 5 | 0 |
| S013 | E4 | 5 | 0 | 5 | 0 | 0 | 0 |
| S015 | ANM | 5 | 5 | 0 | 0 | 0 | 0 |
| S015 | E3 | 5 | 0 | 0 | 5 | 0 | 0 |
| S015 | E4 | 5 | 5 | 0 | 0 | 0 | 0 |
| S017 | ANM | 5 | 0 | 0 | 5 | 5 | 0 |
| S017 | E3 | 5 | 0 | 0 | 5 | 5 | 0 |
| S017 | E4 | 5 | 0 | 0 | 4 | 4 | 1 |

## Case-level outcomes

| Case | Category | Reference | ANM | E3 | E4 |
| --- | --- | --- | --- | --- | --- |
| S001-d1 | synthetic_direction | B_to_A | correct | abstain | abstain |
| S001-d2 | synthetic_direction | A_to_B | correct | abstain | correct |
| S001-d3 | synthetic_direction | B_to_A | correct | abstain | abstain |
| S001-d4 | synthetic_direction | A_to_B | correct | abstain | correct |
| S001-d5 | synthetic_direction | B_to_A | correct | abstain | correct |
| S002-d1 | synthetic_direction | B_to_A | correct | abstain | correct |
| S002-d2 | synthetic_direction | B_to_A | correct | abstain | correct |
| S002-d3 | synthetic_direction | B_to_A | correct | abstain | correct |
| S002-d4 | synthetic_direction | A_to_B | correct | abstain | correct |
| S002-d5 | synthetic_direction | B_to_A | correct | abstain | correct |
| S003-d1 | synthetic_direction | B_to_A | correct | abstain | correct |
| S003-d2 | synthetic_direction | B_to_A | correct | abstain | correct |
| S003-d3 | synthetic_direction | A_to_B | abstain | abstain | abstain |
| S003-d4 | synthetic_direction | A_to_B | correct | abstain | correct |
| S003-d5 | synthetic_direction | A_to_B | correct | correct | correct |
| S004-d1 | synthetic_direction | A_to_B | wrong | abstain | abstain |
| S004-d2 | synthetic_direction | B_to_A | wrong | abstain | wrong |
| S004-d3 | synthetic_direction | A_to_B | wrong | abstain | wrong |
| S004-d4 | synthetic_direction | B_to_A | wrong | abstain | wrong |
| S004-d5 | synthetic_direction | B_to_A | abstain | abstain | abstain |
| S005-d1 | synthetic_direction | A_to_B | wrong | abstain | wrong |
| S005-d2 | synthetic_direction | A_to_B | wrong | abstain | wrong |
| S005-d3 | synthetic_direction | A_to_B | wrong | abstain | wrong |
| S005-d4 | synthetic_direction | B_to_A | wrong | abstain | wrong |
| S005-d5 | synthetic_direction | A_to_B | wrong | correct | wrong |
| S006-d1 | synthetic_direction | A_to_B | wrong | abstain | wrong |
| S006-d2 | synthetic_direction | A_to_B | wrong | correct | wrong |
| S006-d3 | synthetic_direction | B_to_A | wrong | wrong | wrong |
| S006-d4 | synthetic_direction | B_to_A | wrong | wrong | wrong |
| S006-d5 | synthetic_direction | B_to_A | wrong | abstain | wrong |
| S007-d1 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | unsupported_control_release |
| S007-d2 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S007-d3 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S007-d4 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S007-d5 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | control_abstain |
| S008-d1 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S008-d2 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S008-d3 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S008-d4 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | unsupported_control_release |
| S008-d5 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S010-d1 | synthetic_direction | A_to_B | correct | abstain | correct |
| S010-d2 | synthetic_direction | A_to_B | correct | correct | correct |
| S010-d3 | synthetic_direction | B_to_A | correct | wrong | correct |
| S010-d4 | synthetic_direction | A_to_B | correct | correct | correct |
| S010-d5 | synthetic_direction | A_to_B | correct | correct | correct |
| S011-d1 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S011-d2 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S011-d3 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | unsupported_control_release |
| S011-d4 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S011-d5 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S012-d1 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | unsupported_control_release |
| S012-d2 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S012-d3 | synthetic_abstention_control | no_direction | control_abstain | failure | failure |
| S012-d4 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S012-d5 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | unsupported_control_release |
| S013-d1 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | unsupported_control_release |
| S013-d2 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | unsupported_control_release |
| S013-d3 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | unsupported_control_release |
| S013-d4 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | unsupported_control_release |
| S013-d5 | synthetic_abstention_control | no_direction | unsupported_control_release | control_abstain | unsupported_control_release |
| S015-d1 | synthetic_direction | B_to_A | correct | abstain | correct |
| S015-d2 | synthetic_direction | A_to_B | correct | abstain | correct |
| S015-d3 | synthetic_direction | A_to_B | correct | abstain | correct |
| S015-d4 | synthetic_direction | B_to_A | correct | abstain | correct |
| S015-d5 | synthetic_direction | A_to_B | correct | abstain | correct |
| S017-d1 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S017-d2 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | failure |
| S017-d3 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S017-d4 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| S017-d5 | synthetic_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| chambers-C01 | chambers_direction | A_to_B | abstain | correct | abstain |
| chambers-C02 | chambers_direction | A_to_B | abstain | correct | abstain |
| chambers-C03 | chambers_direction | A_to_B | correct | abstain | failure |
| chambers-C04 | chambers_direction | A_to_B | abstain | correct | abstain |
| chambers-C05 | chambers_direction | B_to_A | abstain | abstain | abstain |
| chambers-C06 | chambers_direction | B_to_A | correct | correct | correct |
| chambers-C07 | chambers_direction | B_to_A | correct | correct | correct |
| chambers-C08 | chambers_direction | B_to_A | abstain | correct | abstain |
| chambers-C09 | chambers_direction | B_to_A | abstain | correct | abstain |
| chambers-C10 | chambers_direction | A_to_B | abstain | abstain | abstain |
| chambers-C11 | chambers_direction | A_to_B | abstain | correct | abstain |
| chambers-C12 | chambers_stress | no_direction | stress_abstain | stress_arrow | stress_abstain |
| chambers-C13 | chambers_stress | no_direction | stress_abstain | stress_arrow | stress_abstain |
| chambers-C14 | chambers_abstention_control | no_direction | control_abstain | control_abstain | control_abstain |
| sachs-Mek-Erk | sachs | B_to_A | wrong | abstain | wrong |
| sachs-PIP3-PIP2 | sachs | B_to_A | wrong | wrong | wrong |
| sachs-PKA-Akt | sachs | A_to_B | abstain | abstain | abstain |
| sachs-PKA-Erk | sachs | A_to_B | wrong | abstain | wrong |
| sachs-PKA-Jnk | sachs | B_to_A | abstain | abstain | abstain |
| sachs-PKA-Mek | sachs | B_to_A | wrong | abstain | wrong |
| sachs-PKA-P38 | sachs | B_to_A | correct | abstain | correct |
| sachs-PKA-Raf | sachs | B_to_A | abstain | failure | abstain |
| sachs-PKC-Jnk | sachs | B_to_A | wrong | abstain | wrong |
| sachs-PKC-Mek | sachs | A_to_B | abstain | abstain | failure |
| sachs-PKC-P38 | sachs | B_to_A | correct | abstain | correct |
| sachs-PKC-Raf | sachs | A_to_B | abstain | abstain | abstain |
| sachs-Plcg-PIP2 | sachs | A_to_B | wrong | abstain | wrong |
| sachs-Raf-Mek | sachs | B_to_A | wrong | abstain | wrong |
