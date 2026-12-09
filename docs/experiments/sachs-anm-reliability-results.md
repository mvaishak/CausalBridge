# ANM reliability on Sachs and Causal Chambers

Both offline runs matched all published baseline directions using the frozen
integrated Track B selection and ANM configuration. The two suites answer
different questions and are summarized separately.

| Suite | Cases with reference arrows | Correct | Wrong | Abstained | Execution failures |
|---|---:|---:|---:|---:|---:|
| Sachs CD3/CD28 | 14 | 2 | 7 | 5 | 0 |
| Causal Chambers light tunnel | 11 | 3 | 0 | 8 | 0 |

ANM also abstained on all three Chambers pairs without a reference arrow. Released
coverage is 3/11 among Chambers reference arrows and 3/14 overall. The three
correct releases provide little evidence about performance at higher coverage.
In Sachs, the five direct reference links yielded four wrong directions and one
abstention. The nine indirect links yielded two correct, three wrong and four
abstentions. Sachs pairs reuse variables and cells in one experimental condition.

## Residual spread

| Suite | Correct flagged/testable | Wrong flagged/testable | Abstained flagged/testable |
|---|---:|---:|---:|
| Sachs | 1/2 | 4/7 | 1/5 |
| Causal Chambers | 0/3 | — (no wrong directions) | 1/8 |

These counts use the primary detrended IID test and nominal Holm-adjusted
threshold of 0.05, with a separate family for each suite. The sensitivity checks
gave the same aggregate counts. Six Sachs pairs and one Chambers reference pair
were flagged. The Sachs fractions among correct and wrong directions were
similar, and Chambers gave no wrong releases for comparison. The results do not
support using this check as an automatic filter. A spread flag may reflect
remaining regression error or data structure as well as changing noise spread.
The [evidence policy](anm-evidence-reliability-results.md) then tested that
filter directly, using the ANM-selected direction and no Holm adjustment. It did
not establish an improvement in reliability.

## Historical score gap

The largest three gaps in the 17-pair pilot all belong to wrong answers
(3/17 coverage). In the 38-pair panel, five of the six largest-gap answers are
correct (6/38 coverage), and retaining all original answers gives 13 wrong out
of 26 releases. The six-answer point is descriptive and selected here only to
illustrate the plotted curve. A larger absolute gap is not a reliable signal
across both panels, and the gap is a difference in HSIC scores, not a calibrated
probability. Both panels were already examined. No threshold was selected.

[Risk–coverage figure](../../artifacts/final-delivery/sachs/risk-coverage.png) ·
[Sachs per-case data and saved attempts](../../artifacts/final-delivery/sachs/) ·
[Chambers per-case data and saved attempts](../../artifacts/final-delivery/chambers-anm/)

## Reproduce

Use the frozen Python/NumPy environment recorded in the outputs and fresh
directories. The driver uses the same saved-request ANM producer as `anm-run`
through the native evidence builder, retaining request, sample, configuration,
reproducibility and result files. It computes diagnostics in both directions
before joining evaluator labels. The curves use original saved scores and never
refit the historical pairs.

```sh
uv sync --frozen --dev --extra anm
uv run python -m causalbridge.evaluation.sachs_anm_reliability --output runs/sachs-replay
uv run python -m causalbridge.evaluation.sachs_anm_reliability --suite chambers --output runs/chambers-replay
# With Matplotlib installed, regenerate the plot from the saved CSV.
python scripts/plot_anm_risk_coverage.py runs/sachs-replay/risk-coverage.csv runs/risk-coverage.png
```

[Protocol](sachs-anm-reliability.md).
