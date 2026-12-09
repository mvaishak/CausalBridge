# Causal Chambers light tunnel, `uniform_reference`

Fourteen pairs from the light tunnel's `uniform_reference` experiment (Gamella, Peters and Bühlmann, *Nature Machine Intelligence*, 2025). In that experiment every actuator is sampled independently and uniformly before each measurement, so rows are i.i.d. and each actuator is an independent root. Each pair uses the first 1,000 of the 10,000 published rows.

Of the non-Tübingen, non-Sachs sources reviewed in [observational benchmarks](../../docs/experiments/observational-benchmarks.md), this is the only one that gives i.i.d. continuous pairs with intervention-validated arrows, so it is the only one used directly for Track B.

## Source

| Item | Value |
| --- | --- |
| Archive | <https://causalchamber.s3.eu-central-1.amazonaws.com/downloadables/lt_interventions_standard_v1.zip> (CC BY 4.0) |
| Archive MD5 | `476664d024f88e8b7640998bb5e9ee33`, as published |
| Archive SHA-256 | `8781960b5fff5d752f57566393d4b0f8706cac9b2cd2a3d3226442f17c7bab60` |
| `uniform_reference.csv` in the archive | `dabfabf99e7919941a761335c813063b243f35e0302eb53cfdf69d7c9368719f` |
| `source/uniform_reference_pairs.csv` (first 1,000 rows, used columns) | `c370520ca416872f39427ca552b976f41619f959334d554996580b66faabc303` |
| `source/adjacency_lt_standard.csv` (ground truth, from `causal-chamber-package`) | `753c1376140cbab550b395c05b84dca152e7118a2b9a2587616dd12292bcee22` |
| `runtime/manifest.json` | `22250dec1b96a24b5b8bb09859d76c196783aa90b6c4caeab5d35fb997b493b8` |
| `evaluator/records.json` | `df8bee93838377fd7fdcb72b304ec50b0dc6a775253811c24d1763ee67f5671e` |

An edge X → Y in the ground truth means that intervening on X changes later measurements of Y. A missing edge does not prove there is no effect.

## Pairs

| Case | Pair | Label | Frozen ANM |
| --- | --- | --- | --- |
| C01 | red → current | arrow | abstain |
| C02 | green → current | arrow | abstain |
| C03 | blue → current | arrow | correct |
| C04 | pol_1 → angle_1 | arrow | abstain |
| C05 | pol_2 → angle_2 | arrow | abstain |
| C06 | red → ir_1 | arrow | correct |
| C07 | blue → vis_1 | arrow | correct |
| C08 | pol_1 → ir_3 (Malus's law) | arrow | abstain |
| C09 | pol_2 → vis_3 (Malus's law) | arrow | abstain |
| C10 | l_11 → ir_1 (weak LED) | arrow | abstain |
| C11 | l_31 → ir_3 (weak LED) | arrow | abstain |
| C12 | ir_1, ir_2 (shared light source) | no_direction | abstain |
| C13 | current, vis_1 (shared brightness settings) | no_direction | abstain |
| C14 | red, pol_1 (independent actuators) | no_direction | abstain |

The builder checks each arrow against the adjacency matrix: the edge must exist in one direction and not the other. Each `no_direction` pair must have no edge in either direction. For C12 and C13, the absence of a sensor-to-sensor edge is physical (separate sensors reading the same light), not a statistical result.

Variable text uses real names and units, so E1 and E3 can reveal what a model already knows. Column order is shuffled with a balanced seeded draw within the 11 arrows (6 swapped) and within the 3 `no_direction` pairs. The mapping is recorded in `original_to_runtime_column_order`. Rows keep the published order.

## Frozen ANM check

At 512 rows and threshold 0.001: 3 correct, 11 abstentions, no flags. Only C03, C06 and C07 clear the threshold. For the others, including the strong, nearly linear brightness-to-current effects, the margin stays within ±0.001.

## Rebuild

```bash
curl -L -o lt.zip https://causalchamber.s3.eu-central-1.amazonaws.com/downloadables/lt_interventions_standard_v1.zip
unzip -o lt.zip lt_interventions_standard_v1/uniform_reference.csv
uv run python -c "from pathlib import Path; from causalbridge.discovery.controlled_sources import extract_chambers; extract_chambers(Path('lt_interventions_standard_v1/uniform_reference.csv'), Path('data/causal-chambers-lt-v1/source/uniform_reference_pairs.csv'))"
uv run python -m causalbridge.discovery.controlled_sources
```
