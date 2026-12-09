# Frozen ANM evidence policy v1

This policy was recorded before computing its paired outcomes on the opened
Sachs and Causal Chambers suites. Prior historical results and diagnostic
summaries were already known. The comparison on these suites is exploratory.
A future evaluation needs separate source groups and a freeze before their
results are inspected.

## Rule

Run the original ANM with the integrated-38 sampling, configuration and
threshold. For a directional answer, inspect the existing cross-fitted
mean-detrended IID residual-spread test in the direction ANM chose. Withhold the
method result if its nominal p-value is at or below 0.025. The model then gets
the existing E3 package with the same variable labels, units, displayed rows
and summary. Otherwise send unchanged E4. If the test is unavailable, record
that reason and leave E4 unchanged. Keep original ANM abstentions and execution
failures in their original categories. Never replace a direction with its
opposite.

Reuse the nominal 0.025 cutoff from the prior within-pair adequacy analysis
(0.05 divided across two possible directions). This is a fixed screening
heuristic. The selected direction and check use the same data, and the IID
permutation scheme cannot account for unknown dependence. The cutoff is
not a calibrated confidence or false-positive guarantee. The diagnostic also
cannot verify confounding, feedback, structural noise, or causal truth.
Compute both directional checks where possible. Score gaps are recorded for
audit but do not affect the decision. The earlier Holm analysis joined
benchmark reference directions and remains separate from this label-free rule.

## Comparison

Compare unchanged E4 with the frozen policy on the same cases. For offline
metrics, a withheld ANM direction is a separate policy abstention. Correct
yield, wrong yield, and coverage use all cases with a reference arrow in the
suite, including original abstentions and failures. Report counts and paired
changes. Report the three Chambers cases without reference arrows separately.
A decline in wrong yield accompanied by lower coverage can come from withholding
and does not imply that we corrected any direction.

Prepare model inputs and audit records without loading labels, then score the
frozen bundle separately. Keep scores, diagnostic p-values, action reasons and
reference labels out of prompts when evidence is withheld. For live comparisons,
freeze the same model, settings, prompt condition and checker for both arms.
Report the complete paired outcomes and the cases where the model inputs
actually differ. There are no live outcomes in this offline assessment.
