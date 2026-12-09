# Controlled mechanisms v1

Seventeen bivariate mechanisms, five seeded draws each: 85 cases of 500 rows. The generator is `causalbridge.evaluation.controlled_mechanisms`, seed 261.

- `runtime/` holds two unlabeled columns per case and `manifest.json` with file hashes and variable text. Every case uses "Variable 1" and "Variable 2", so names carry no information and abstaining is the correct E1 answer for every case.
- `evaluator/records.json` holds the labels. Read it only after a run.

Column order is shuffled per case with a balanced seeded draw: 25 scored cases have the cause first and 25 have it second. `original_to_runtime_column_order` records the mapping, and `reference_direction` is in runtime-column terms. S016 keeps its rows in time order. No other rows are reordered.

## What counts as correct

`reference_direction` is `first_to_second`, `second_to_first`, or `no_direction`. For `no_direction`, abstaining is the correct answer and any released arrow is wrong. `causal_direction` records the generating arrow, when there is one, even where it is not scored.

| Mechanism | Situation | Scored | Frozen ANM, 5 draws |
| --- | --- | --- | --- |
| S001 | Linear, uniform cause and uniform noise | arrow | 5 correct |
| S002 | Cubic mean, independent Gaussian noise | arrow | 5 correct |
| S003 | Sigmoid mean, independent Gaussian noise | arrow | 4 correct, 1 abstain |
| S004 | Noise spread grows with the cause (mechanism-study form) | arrow | 4 wrong, 1 abstain |
| S005 | Noise multiplies the mean | arrow | 5 wrong |
| S006 | Noise inside an exponential (post-nonlinear) | arrow | 5 wrong |
| S007 | Linear-Gaussian, same law both ways | no_direction | 3 abstain, 2 released |
| S008 | Half the rows generated in each direction | no_direction | 4 abstain, 1 released |
| S009 | Real arrow too weak to detect at n=500 | no_direction | 5 abstain |
| S010 | Near-deterministic exponential, small additive noise | arrow | 5 correct |
| S011 | Hidden common cause, no direct arrow | no_direction | 4 abstain, 1 released |
| S012 | Weak direct arrow plus a stronger hidden cause | no_direction | 3 abstain, 2 released |
| S013 | Selection on an unrecorded collider | no_direction | 5 released |
| S014 | Measurement error on the cause | arrow | 5 wrong |
| S015 | Unrecorded mediator, non-Gaussian noise | arrow | 5 correct |
| S016 | Effect depends on its own previous value | arrow | 5 wrong |
| S017 | Simultaneous feedback | no_direction | 5 abstain |

## Labels changed after review

S001, S010, S015 and S016 were linear-Gaussian in the first version, so their scored arrows were not recoverable from the data. Each now uses a uniform cause and uniform noise, a nonlinear mean, or Laplace or uniform noise, while keeping its intended limitation. S009 and S012 keep their generating arrow in `causal_direction` but are scored `no_direction`: S009 has no detectable dependence, and S012's confounding means the bivariate law does not identify the arrow. S004 now uses the spread from the ANM mechanism study. S013 uses different marginals, so the selected pair is no longer swap-symmetric.

## Checking labels against the data

`expected_anm` lists the outcomes the mechanism predicts for the frozen ANM, and `expected_anm_reason` says why. The check runs the 512-row ANM from `configs/final-track-b-integrated-38.json` at threshold 0.001 through the native E1–E4 builder, then reads labels:

```bash
uv run --extra anm python -m causalbridge.evaluation.controlled_anm_check \
  --suite data/controlled-mechanisms-v1 --work runs/controlled-check-01 \
  --output artifacts/controlled-anm-check-v1/controlled-mechanisms-v1.json
```

One case is flagged: S003-d3 abstains at margin −0.0002 where `correct` was expected. The other four S003 draws are correct, so this is a near-tie in one draw rather than a label error, and the case is kept.

## Regenerate

```bash
uv run python -m causalbridge.evaluation.controlled_mechanisms
```

`tests/test_controlled_suites.py` checks that a fresh run reproduces every file byte for byte.

| File | SHA-256 |
| --- | --- |
| `runtime/manifest.json` | `7084b9db54b682e88f92623255b66d36a0f85fcc0d12e44b4839b27d1980b544` |
| `evaluator/records.json` | `97efe1ce7d4724a105e184d9232ec938947698252bb2e7bb71844d14db8012cb` |

Per-case data hashes are in `runtime/manifest.json`.
