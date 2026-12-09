# Sachs ANM reliability protocol

Base: scientific consolidation commit `fab3938`. Freeze this protocol before
calculating new diagnostics. The previously published Sachs ANM counts are known.

- Use all 14 prepared Sachs CD3/CD28 cases (one experimental condition and one
  source group). Use the selection and 512-row ANM configuration from
  `configs/final-track-b-integrated-38.json` including threshold 0.001. Save original
  requests before fitting through the existing producer. Compare each new decision
  with its saved baseline and retain any disagreement.
- Reuse `anm_real_noise.py` and its existing numerical settings. Calculate the
  median-centered absolute residual spread contrast across training-derived cause
  bins in both directions before reading evaluator labels. The primary diagnostic
  is the IID permutation p-value after cross-fitted quadratic residual-mean
  correction, Holm adjusted over all 14 benchmark-reference directions, at 0.05.
  Keep missing p-values as planned slots and report them separately. Show raw IID
  and detrended saved-row block checks as sensitivities, with separate Holm
  families. Block shuffling is a heuristic. Report flagged/testable counts by
  correct, wrong, abstained and error outcomes. Treat the p-values as nominal:
  residual estimation, correlated cases and unknown sampling dependence constrain
  interpretation. A flag indicates changing estimated residual spread and does
  not establish changing structural noise or explain a particular error.
- Read the 55 historical attempts at the saved primary split from the decision
  audit. Verify their record digest. Use the absolute difference between the two
  original HSIC scores. Rank only originally released directions within each
  panel. Keep tied scores together and include the zero-coverage endpoint (risk
  undefined). Coverage and correct/wrong yields use all scheduled pairs; risk
  uses retained directional answers. Use unweighted counts, report both panels
  separately, and never select a cutoff. This describes retention of existing
  outputs and cannot turn an original abstention into an answer.

This is a descriptive case study. No LLM calls, new release policy, calibration
claim or unseen-data validation is part of this run.

## Causal Chambers cross-check

Added after the Sachs run and before running Chambers for this study. Apply the
same frozen method, checks and reporting to all 14 prepared light-tunnel pairs.
Use the 11 benchmark arrows as a separate Holm family. For the three pairs
without a reference direction, record direction release or abstention separately
and exclude them from reference-direction diagnostics. No recorded edge is not
proof of no causal effect. Report both suites independently. The previous
published Chambers baseline is known, so neither suite is a fresh holdout for
claims made after inspecting those results.
