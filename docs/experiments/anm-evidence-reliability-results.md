# ANM evidence reliability v1 results and integration handoff

The fixed screening rule reduced wrong directional releases on Sachs at the
cost of correct answers and coverage. On Causal Chambers, it removed a correct
answer and prevented no errors. On the synthetic controlled mechanisms, it
withheld 8 wrong and 5 correct directions. It caught the noise-spread violations
it is designed to detect (multiplicative and heteroscedastic noise). It also
withheld every near-deterministic correct answer and kept the post-nonlinear,
measurement-error and serial-dependence errors. The simple policy does not
establish an improvement in causal reliability. It trades coverage for fewer
wrong releases, and it only targets one assumption failure.

## Paired offline results

Each yield is its count divided by all cases with a benchmark arrow in the
suite. Coverage counts retained directional answers over that same denominator.
Original ANM abstentions and additional policy abstentions are separate. There
were zero execution failures in both suites. These are statistical-evidence
outputs before any LLM or verification.

| Dataset and arm | Correct yield | Wrong yield | Coverage | Original abstentions | Policy abstentions |
|---|---:|---:|---:|---:|---:|
| Sachs unchanged | 2/14 (14.3%) | 7/14 (50.0%) | 9/14 (64.3%) | 5 | 0 |
| Sachs screened | 1/14 (7.1%) | 4/14 (28.6%) | 5/14 (35.7%) | 5 | 4 |
| Chambers unchanged | 3/11 (27.3%) | 0/11 (0.0%) | 3/11 (27.3%) | 8 | 0 |
| Chambers screened | 2/11 (18.2%) | 0/11 (0.0%) | 2/11 (18.2%) | 8 | 1 |
| Synthetic unchanged | 24/50 (48.0%) | 24/50 (48.0%) | 48/50 (96.0%) | 2 | 0 |
| Synthetic screened | 19/50 (38.0%) | 16/50 (32.0%) | 35/50 (70.0%) | 2 | 13 |

- **Sachs.** The policy withheld three wrong and one correct direction. Wrong
  yield fell by 21.4 percentage points, correct yield fell by 7.1 points and
  coverage fell by 28.6 points. Among directional answers, 2/9 baseline and 1/5
  screened answers matched the reference.
- **Chambers.** The policy withheld one correct direction. Correct yield and
  coverage fell by 9.1 percentage points each. All three pairs without a
  reference arrow kept their original ANM abstentions in both arms.
- **Synthetic.** The policy withheld 8 wrong and 5 correct directions. Wrong
  yield fell by 16 percentage points, correct yield fell by 10 points and
  coverage fell by 26 points. Among directional answers, 24/48 baseline and
  19/35 screened answers matched the reference. Of the 11 releases on the 35
  cases without a reference arrow, the policy withheld 2 (both collider
  selection).

## Synthetic mechanisms

The [controlled suite](../../data/controlled-mechanisms-v1/README.md) records
which assumption holds or fails in each mechanism, so it shows which failures the
spread check can detect. The five draws of a mechanism share one generator and
are not independent, so read the table by mechanism. These policy outcomes were
first computed during review on 2026-12-09, after the policy was frozen. The
baseline ANM outcomes were already published.

C = correct, W = wrong, A = ANM abstention, R = released without a reference
arrow, P = policy abstention.

| Mechanism | Reference | Unchanged | Screened |
|---|---|---|---|
| S001 linear, uniform noise | arrow | 5C | 5C |
| S002 cubic, Gaussian noise | arrow | 5C | 5C |
| S003 sigmoid, Gaussian noise | arrow | 4C 1A | 4C 1A |
| S004 heteroscedastic noise | arrow | 4W 1A | 2W 2P 1A |
| S005 multiplicative noise | arrow | 5W | 5P |
| S006 post-nonlinear | arrow | 5W | 5W |
| S007 linear Gaussian | none | 3A 2R | 3A 2R |
| S008 mixture of directions | none | 4A 1R | 4A 1R |
| S009 weak signal | none | 5A | 5A |
| S010 near-deterministic nonlinear | arrow | 5C | 5P |
| S011 hidden common cause | none | 4A 1R | 4A 1R |
| S012 confounded weak direct | none | 3A 2R | 3A 2R |
| S013 collider selection | none | 5R | 3R 2P |
| S014 measurement error on cause | arrow | 5W | 5W |
| S015 hidden mediator | arrow | 5C | 5C |
| S016 serial dependence | arrow | 5W | 4W 1P |
| S017 feedback | none | 5A | 5A |

The check withheld nothing where the additive-noise assumptions hold (S001–S003,
S015). It removed most errors caused by changing noise spread (S004, S005). It
did not detect post-nonlinear distortion, measurement error, or serial
dependence, which leave the residual spread roughly constant. On S010, where
there is very little noise, it withheld five correct answers. A flag means the
estimated residual spread changes. It is not a general test of whether an ANM
direction is reliable.

The comparison uses the tests for the **ANM-selected** direction and a fixed
nominal cutoff of 0.025. The [earlier diagnosis](sachs-anm-reliability-results.md)
used the **benchmark-reference** direction and suite-level Holm adjustment.
Its diagnostic flag counts answer a separate question. Historical score-gap
curves were inconsistent and no score-gap cutoff entered this rule. The
prepared Sachs, Chambers, and synthetic controlled suites already had published
ANM results. Only the synthetic policy outcomes were computed after the freeze. The historical Tübingen roster has no untouched eligible holdout.
A fresh source-separated suite could evaluate the same frozen rule without
selecting it again. Sachs reuses one source condition, and Chambers releases
were sparse, so we report descriptive counts and no inferential claims.

## Reproduce and inspect

The [frozen policy](anm-evidence-reliability-policy.md) keeps the original ANM
producer, request format, configuration, and threshold. Preparation can reuse
the saved request records or generate new attempts with the same configuration.
It accepts any suite with the existing controlled-suite runtime manifest. It
does not need the evaluator directory. Scoring reads labels separately and
verifies the prepared bundle and runtime hashes first.

```sh
uv sync --frozen --extra anm --group dev
SUITE=data/sachs-cd3cd28-v1
ATTEMPTS=artifacts/final-delivery/sachs/anm
BUNDLE=runs/sachs-policy-replay
uv run python -m causalbridge.evaluation.anm_evidence_reliability prepare \
  --suite "$SUITE" --attempts "$ATTEMPTS" --bundle "$BUNDLE"
uv run python -m causalbridge.evaluation.anm_evidence_reliability score \
  --suite "$SUITE" --bundle "$BUNDLE" --output runs/sachs-policy-replay-results
```

For Chambers, use `data/causal-chambers-lt-v1`, the attempts in
`artifacts/final-delivery/chambers-anm/anm`, and fresh output paths. Chambers
sensor values are quantized, so many sampled rows are exact duplicates. Their
residual differences can be exactly zero on one machine and about 1e-16 on
another, which moves the median-positive-distance HSIC bandwidth. The refitted
score can then differ from the saved one by up to about 1%. When this happens,
`prepare` checks the refitted residuals against the saved record and recomputes
the scores with the saved bandwidths, which must match exactly. The frozen ANM
and the original reconstruction check are unchanged. Re-preparing from the
saved attempts on Apple Silicon reproduced both evidence arms and case results.
A fresh run without `--attempts` gave the same Chambers decisions, p-values and
policy actions. For synthetic or another new suite, omit `--attempts`. Preparation then saves
the originals in `BUNDLE/anm`. The saved outputs were generated with the Python
and NumPy versions listed in their manifests. On another machine, the evidence
arms, decisions, p-values and case results match, but floating-point values in
`audit.json`, and therefore the manifest hashes, can differ in the last digits.

| Path within each suite output | Contents |
|---|---|
| `bundle/unchanged.json` | Raw E4 model evidence keyed by opaque case ID |
| `bundle/assessed.json` | Same E4 where retained and existing E3 where withheld |
| `bundle/audit.json` | Exact A/B labels, units, runtime column indices, original request, scores, both directional spread checks and reason for the decision |
| `bundle/manifest.json` | Frozen policy, runtime and bundle hashes |
| `evaluation/case-results.json` | Evaluator-only reference and paired outcomes |
| `evaluation/metrics.json` | Exact counts, denominators, transitions and hashes |

[Sachs evidence and metrics](../../artifacts/final-delivery/anm-evidence-reliability-v1/sachs/) ·
[Chambers evidence and metrics](../../artifacts/final-delivery/anm-evidence-reliability-v1/chambers-anm/) ·
[Synthetic evidence and metrics](../../artifacts/final-delivery/anm-evidence-reliability-v1/controlled-mechanisms/)

## Integrated runner handoff

Use one independent native journal per arm, with the same pinned model
identity, configuration, protocol and settings. The loader binds both arms to
the verified original attempts. Use the directory with the saved ANM requests
that belongs to the bundle. The model prompt should only carry native evidence
generated by the runner. The audit and evaluator records are for the analyst.

Once the team approves a run, use the following from the repository root with
the chosen model configuration and model identity. This example uses Sachs.
The existing runner schedules S0 and S1 for each case. Use its S2 replay
to measure checker decisions on the S1 results.

```python
from pathlib import Path

from causalbridge.evaluation.anm_evidence_reliability import ARMS, load_arm
from causalbridge.evaluation.integration import COMPACT_PROTOCOL, IntegratedRunner
from causalbridge.llm.api_client import model_from_config_file

suite = Path("data/sachs-cd3cd28-v1")
bundle = Path("artifacts/final-delivery/anm-evidence-reliability-v1/sachs/bundle")
attempts = Path("artifacts/final-delivery/sachs/anm")
model = model_from_config_file(Path("path/to/frozen-model-config.json"))
for arm in ARMS:
    packages = load_arm(suite, bundle, arm, attempts=attempts)
    runner = IntegratedRunner(
        Path("runs/policy-live") / arm,
        model_identity="replace-with-recorded-model-identity",
        config=model.config,
        protocol=COMPACT_PROTOCOL,
        observation_kind="real_observational",
    )
    result = runner.run(packages, model)
    runner.replay_s2(result["manifest_id"])
```

Join the two journals and the evaluation records by case ID and prompt
condition after inference. Report correct yield, wrong yield and coverage
before and after checking. Track explicit abstentions, execution failures,
and checker rejections separately. Keep no-reference cases separate. Report
changes on all reference cases and on the four Sachs, one Chambers and 15
synthetic cases where the method evidence differs. For synthetic, the saved
attempts are in `bundle/anm`, so call `load_arm` without `attempts`. Identical-input cases help interpret
nondeterministic variation. The offline check validates evidence delivery,
not the downstream model effect.
