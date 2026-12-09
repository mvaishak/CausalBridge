# Controlled suites v1

This extends the [ANM mechanism study](anm-mechanism-study-v1.md), which compared independent and heteroscedastic noise and did not test confounding or temporal dependence. There are three suites, all in one format:

| Suite | Cases | Arrows | `no_direction` | Variable text |
| --- | ---: | ---: | ---: | --- |
| [`data/controlled-mechanisms-v1`](../../data/controlled-mechanisms-v1/README.md) | 85 (17 mechanisms × 5 draws) | 50 | 35 | "Variable 1", "Variable 2" |
| [`data/sachs-cd3cd28-v1`](../../data/sachs-cd3cd28-v1/README.md) | 14 | 14 | 0 | Real protein names and units |
| [`data/causal-chambers-lt-v1`](../../data/causal-chambers-lt-v1/README.md) | 14 | 11 | 3 | Real device names and units |

[Observational benchmarks](observational-benchmarks.md) explains why Causal Chambers is the only other outside source used.

## Format

Each suite has `runtime/` (rows, variable text, per-file SHA-256) and `evaluator/records.json` (labels). Labels use runtime-column terms: `first_to_second`, `second_to_first`, or `no_direction`. For `no_direction`, abstaining is correct and any released arrow is wrong. Column order is shuffled per case with a balanced seeded draw and recorded in `original_to_runtime_column_order`. An answer that always picks column 1 is therefore right on about half the arrows, not all of them.

`causalbridge.discovery.controlled` loads a suite:

- `load_runtime(root)` verifies hashes and returns the same `RuntimePair` objects as the Tübingen loader, with opaque `D2xxx`, `D3xxx` or `D4xxx` IDs. It never opens `evaluator/`.
- `prepare_controlled(root)` adds evaluator rows joined by case and hash. It returns the same `PreparedPilot` type as `prepare_pilot`.

`select_pair`, `anm-run` and the native E1–E4 builder accept these pairs unchanged. The existing scorer accepts only the two arrows. Scoring `no_direction` is being added on the scoring side.

## Label check

`causalbridge.evaluation.controlled_anm_check` runs the frozen 512-row ANM from `configs/final-track-b-integrated-38.json` at threshold 0.001. It builds E1–E4 for every case, reads labels only after all fits, and flags any case whose outcome is not in `expected_anm`. No model is called. Results are saved in [`artifacts/controlled-anm-check-v1`](../../artifacts/controlled-anm-check-v1).

| Suite | Correct | Wrong | Abstain | Released without reference | Flagged |
| --- | ---: | ---: | ---: | ---: | --- |
| Controlled mechanisms | 24 | 24 | 26 | 11 | S003-d3 |
| Sachs CD3/CD28 | 2 | 7 | 5 | 0 | none |
| Causal Chambers | 3 | 0 | 11 | 0 | none |

The first check flagged S001, S004, S013 and S015. S001 and S015 abstained or erred too often for cases meant to satisfy the assumption, S004's symmetric spread did not mislead ANM the way the mechanism study's spread did, and S013's selection was swap-symmetric. Each generator was changed and is described in the mechanism README. S003-d3 remains flagged: one of five sigmoid draws abstains at margin −0.0002.

## Reproduce

```bash
uv sync --frozen --dev --extra anm
uv run python -m causalbridge.evaluation.controlled_mechanisms
uv run python -m causalbridge.discovery.controlled_sources
uv run --extra anm python -m pytest tests/test_controlled_suites.py -q
```

The test rebuilds every suite byte for byte, checks the recorded column mapping, confirms the runtime loader needs no labels, runs the frozen ANM and E1–E4 on all 113 cases, and compares outcomes and flags with the saved check.

## What this does not do

No language model was called. The frozen pilot, the opened 38-pair panel, and the 0.001 threshold are unchanged. The check is a mechanism diagnostic, not a calibration of the threshold and not a held-out result.
