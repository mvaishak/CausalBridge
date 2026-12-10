# Archived GPT checker evaluation

December 9, 2026. Deterministic replay of the latest available native Track B checker, `direction-checker-0.3`, is complete. **It prevents no incorrect direction answers or unsupported control releases in either configuration.** Raw E4 releases are unchanged. After cached reliability routing, it rejects one reference-correct synthetic answer for an unavailable citation, reducing useful output.

## Implementation, documentation and established findings

Fetched repository branches and reviewed `src/causalbridge/verifier/{checks,bindings}.py`, `discovery/schemas.py`, native package/receipt construction, `docs/kris-checker03.md`, `docs/kris-phase6-offline-acceptance.md`, `docs/track_b_integration_contract.md` and `docs/reviews/final-checker-evaluation.md`. No later Track B checker implementation was found in the fetched refs. Checker, binding, schema and integration source bytes match the completed GPT baseline's source snapshot. This evaluates the checker's incremental contribution after generation; it isn't an old-versus-new checker experiment.

Checker 0.3 adds finite continuous numeric comparison with relative and absolute tolerances of `1e-12` after binding validation. Identity, citation location, count and categorical checks retain their exact semantics. The documented smoke replay establishes that machine-precision copying differences can pass without relaxing identity checks. Offline acceptance establishes execution, caching and scorer integration against scripted fixtures. Neither establishes causal reliability.

Existing natural Qwen results already show the utility risk. On the original 17-pair E1–E4 panel, five answered proposals were suppressed: three wrong and two correct; E4 was unchanged. On the later 38-pair panel, E4 lost three correct answers and no wrong answers. Those opened-label observations remain historical exploratory findings, separate from this GPT replay.

The newer Track A keyword question check and model second-reader experiments address parsed graph/CPT queries. They don't consume native `DirectionPrediction`/ANM packages. Track A's keyword check loses correct answers on paraphrases; a second reader requires different inputs and model inference. Neither was transplanted into this evaluation. The hosted API adapter is transport, not a new evidence checker.

## Compatibility and preservation

The original 98-case roster contains 96 scored cases and two unscored Chambers stress cases. Both configurations reuse the same archived `gpt-5.6-luna`, low-reasoning, compact S1 outputs. Raw E4 uses its original evidence. Cached routing uses exactly its saved selection of 19 E3 and 79 E4 responses, with each response's original evidence, response ID, run ID, prompt digest and package digest. No reliability diagnostic is added to an E3 package and no prediction is rebound to a different card.

The baseline wrapper didn't save IntegratedRunner verification receipts. A small offline adapter reconstructs checker context from independently archived pre-execution requests/native packages and provider-native output. All 196 provider responses are parsed and matched to their saved predictions before selection. Expected package identities come from the original request/package; expected proposal identities come from the independently parsed provider response. Contexts are explicitly **derived replay inputs, not contemporaneous runner receipts**. This supports deterministic typed-claim evaluation, without claiming historical runner/journal certification.

All 1,395 baseline and 17 routing manifest entries match before and after replay. Original ANM request/result records match each selected native package. Four existing E4 binding failures remain failures in both configurations and are skipped: Chambers C03, S012-d3, S017-d2 and Sachs PKC/Mek. They earn no checker credit. No schema/binding repair, API call, ANM fit, diagnostic rerun, threshold change or checker modification occurred. New API cost is $0.

## GPT with raw ANM evidence (E4)

All released answers remain released. The checker retains all 26 reference-correct direction answers, rejects zero correct answers, prevents zero incorrect answers, and leaves all 20 wrong direction answers and ten synthetic control violations in place. These counts describe the roster; no pooled accuracy claim is made across systems.

| Scored category | N | Correct/wrong before → after | Correct yield | Wrong yield | Coverage | Selective accuracy |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Synthetic directions | 40 | 22/13 → 22/13 | 55.0% | 32.5% | 87.5% | 62.9% |
| Chambers directions | 11 | 2/0 → 2/0 | 18.2% | 0.0% | 18.2% | 100.0% |
| Sachs directions | 14 | 2/7 → 2/7 | 14.3% | 50.0% | 64.3% | 22.2% |

Every metric in this table has a zero before/after change. Synthetic control violations remain 10/30, with 18 upstream abstentions and two failures. Chambers C14 remains abstained, with zero violations in one case. Both stress cases remain abstained and unscored.

## GPT with completed cached reliability routing

The checker retains 23 of 24 reference-correct direction answers and rejects one. It prevents zero incorrect answers and leaves all 12 wrong direction answers and eight synthetic control violations in place.

| Scored category | N | Correct/wrong before → after | Correct yield | Wrong yield | Coverage | Selective accuracy |
| --- | ---: | --- | --- | --- | --- | --- |
| Synthetic directions | 40 | 21/8 → 20/8 | 52.5% → 50.0% | 20.0% → 20.0% | 72.5% → 70.0% | 72.4% → 71.4% |
| Chambers directions | 11 | 2/0 → 2/0 | 18.2% → 18.2% | 0.0% → 0.0% | 18.2% → 18.2% | 100.0% → 100.0% |
| Sachs directions | 14 | 1/4 → 1/4 | 7.1% → 7.1% | 28.6% → 28.6% | 35.7% → 35.7% | 20.0% → 20.0% |

Synthetic correct yield and coverage each fall 2.5 percentage points; selective accuracy falls 0.985 points. All other directional metric changes are zero. Synthetic control violations remain 8/30, with 20 upstream abstentions and two failures. C14 and both stress outcomes are unchanged. On controls, correct-arrow yield is zero; coverage and wrong yield equal the violation rate. Selective accuracy is zero when control arrows are released and undefined when none are released.

The prior routing improvement, including synthetic wrong answers falling from 13 to eight and control violations from ten to eight, belongs entirely to evidence selection. The checker adds no such improvement.

## Detected failures and limits

There are 113 unique eligible response checks across the two dependent configurations: 110 pass and three fail. Per configuration, E4 has 93 passes, one failure and four skipped upstream failures; routing has 91 passes, three failures and the same four skips. A failed check on an already-abstaining prediction prevents no release.

| Response | Original decision | Checker finding | Incremental effect |
| --- | --- | --- | --- |
| Chambers C02 / D4009-E4 | Abstain | `n_display=[16,0]` contradicts scalar count 16 | None; already withheld in both configurations |
| S005-d3 / D2068-E3 | Abstain | Cites correlation 0 when supplied correlation is null | None; already withheld after routing |
| S010-d5 / D2049-E3 | Correct A_to_B | Cites correlation 0 when supplied correlation is null | One correct answer withheld after routing |

The S010-d5 row citations pass. Its correlation claim is unsupported, so rejection is warranted by the citation policy even though the final arrow matches the reference. This is a citation correction with a utility cost. The checker doesn't infer the missing correlation from displayed rows.

Evidence integrity checks establish that the package, sample, request, mapping and output are the intended archived objects. No new integrity defect is found. Citation checks establish that the submitted typed values exist and match their referenced fields. The three findings above pass the original schema/binding layer and are additional citation findings.

Causal support remains a separate boundary. The checker verifies that a cited method direction equals the saved method result; it doesn't test ANM assumptions, hidden confounding, feedback, identification, diagnostic calibration or the truth of the final arrow. It permits qualified disagreement with ANM and empty claim sets, and doesn't interpret unrestricted prose or require a complete argument. Correctly copying a wrong ANM preference therefore passes. All remaining wrong arrows and control violations in this replay illustrate that limit. Regression controls establish implemented rule behavior under injected corruption, not natural error-detection rates or causal correctness.

Counts retain every scheduled scored case in its category denominator. Correct/wrong yield divides released correct/wrong arrows by N; coverage divides all released arrows by N; selective accuracy divides correct releases by all releases. Checker withholding is recorded separately from upstream abstention and execution failure. Labels remain evaluator-only. Opened labels, dependent mechanism draws/shared real systems, literature references and one archived response per cell limit generalization. These results provide no evidence that this checker reduces unsupported causal conclusions while preserving useful answers on this roster.

## Reproduction and verification

From the repository root, choose a fresh output directory:

```sh
PYTHONPATH=src .venv/bin/python artifacts/checker-gpt-replay-20261209-01/replay.py \
  --output /tmp/checker-gpt-replay-fresh
```

The adapter prohibits network sockets and ANM execution, refuses output overwrite, and preserves source-response lineage. Two executions produced byte-identical outputs. Targeted checker, numeric-tolerance, ANM-binding and baseline tests: 131 passed. Ruff lint and formatting pass for the adapter.

`results/metrics.json` contains complete before/after metrics and deltas. `results/checks.json` and `derived-contexts.json` preserve decisions and reconstructed contexts. `case-results.json`/CSV preserve all 196 condition/case rows and original identities; `suppressed.json` contains the single incremental rejection. `validation.json` records independent accounting and preservation checks. These are additive artifacts; historical reports and predictions remain unchanged.
