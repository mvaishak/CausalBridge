# Controlled mechanisms v1

This extends the [ANM mechanism study](anm-mechanism-study-v1.md). That study compared independent additive noise with one heteroscedastic violation for a cubic and a sine, and it did not test confounding or temporal dependence. The cases here add those limitations, plus ambiguity and weak signals. They are generating stories, not ANM scores and not model calls.

Tübingen and Sachs are excluded. Other observational datasets with a defensible direction are listed in [observational benchmarks](observational-benchmarks.md). None of those datasets is downloaded here.

## Sample

`causalbridge.evaluation.controlled_mechanisms` draws 17 cases from seed 261, in the order `S001` through `S017`. Each case has 500 rows. Runtime files in `data/controlled-mechanisms-v1/runtime/` have two unlabeled columns. `data/controlled-mechanisms-v1/records.json` holds the generating direction when one exists, the limitation, and the sample correlation.

Regenerate from the repository root:

```bash
PYTHONPATH=src python -c "from pathlib import Path; from causalbridge.evaluation.controlled_mechanisms import write_dataset; write_dataset(Path('data/controlled-mechanisms-v1'))"
```

The committed files must match that command. The production ANM threshold is not read or changed.

## Where additive independent noise holds

| Case | Mechanism | Sample correlation |
| --- | --- | ---: |
| S001 | Linear mean, independent additive noise | 0.9714 |
| S002 | Cubic mean, independent additive noise | 0.9118 |
| S003 | Sigmoid mean, independent additive noise | 0.9011 |

S001 is still linear-Gaussian, so a method that needs nonlinear or non-Gaussian structure cannot separate the two directions even though the noise is independent of the cause.

## Where that assumption fails

| Case | What fails | Sample correlation |
| --- | --- | ---: |
| S004 | Noise spread grows with the cause | 0.8876 |
| S005 | Noise multiplies the mean | 0.8337 |
| S006 | An exponential map sits outside additive noise | 0.8498 |

The generating arrow remains first to second. The violation is the noise model.

## Ambiguity and signal strength

| Case | Situation | Reference | Sample correlation |
| --- | --- | --- | ---: |
| S007 | Linear-Gaussian equivalence | no arrow scored | 0.6807 |
| S008 | Half the rows generated in each direction | no arrow scored | 0.6068 |
| S009 | Weak signal | first to second | 0.0135 |
| S010 | Near-deterministic linear effect | first to second | 0.9998 |

## Other limitations

| Case | Situation | Reference | Sample correlation |
| --- | --- | --- | ---: |
| S011 | Hidden common cause, no direct arrow | no arrow | 0.8729 |
| S012 | Weak direct arrow plus a stronger common cause | first to second, confounded | 0.8420 |
| S013 | Rows kept only when an unrecorded collider is large | no arrow | −0.5365 |
| S014 | Column 1 is a noisy copy of a latent cause | first to second | 0.7565 |
| S015 | Effect passes through an unrecorded mediator | causal order only | −0.9208 |
| S016 | Effect depends on its own previous value | first to second; rows are not independent | 0.9598 |
| S017 | Each variable enters the other's equation | cycle | 0.8390 |

S011 is associated without a direct effect. S013 induces a negative association by selection. Neither case has a reference arrow.

## What this does not do

No ANM fit, permutation test, or language-model call was run. The 24-world mechanism study remains the scored comparison of independent and heteroscedastic noise. These files do not change the frozen pilot, the opened 38-pair panel, or the 0.001 threshold.
