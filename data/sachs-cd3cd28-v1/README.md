# Sachs CD3/CD28, observational condition

Fourteen cause-effect pairs from the CD3/CD28 condition of Sachs et al. (2005): 853 single cells, 11 phosphoproteins and phospholipids. Only this unperturbed condition is used. No inhibitor or activator condition is mixed in.

## Source

| Item | Value |
| --- | --- |
| Archive | <https://zenodo.org/records/7681811/files/sachs.zip?download=1> (DOI 10.5281/zenodo.7681811, CC BY 4.0) |
| Archive MD5 | `d50ccd7f88bb3705bcf6eda3978bcc41`, as listed on Zenodo |
| Archive SHA-256 | `42d3c5eef7804ce065dec7e16edebb606e0e5b4ae6298310e55e1ca053b959b2` |
| `source/cd3cd28.csv` (`Data Files/cd3cd28.csv`) | `07087f7020995980f998b6683a85bb974b6e129cd4ce3a8cd55633ab79b814d0` |
| `source/GroundTruth.csv` (consensus graph) | `67b05a985ce34957a9e7b482487600252585196059d446212819e28f2cc3f9cb` |
| `runtime/manifest.json` | `03a8a0ad6f2bf67ea802324dd05c1c7ead2b899649e3fe6046f464c875770957` |
| `evaluator/records.json` | `74b005ad366e3b7d313c389a087ba8227a345db94f68eb23c104a7fb31c71ca2` |

Sachs, K., Perez, O., Pe'er, D., Lauffenburger, D. A. and Nolan, G. P. (2005). Causal protein-signaling networks derived from multiparameter single-cell data. *Science* 308, 523–529.

## Labels

An edge is included when it is in the consensus graph and Sachs et al. recovered it in the same direction (Table 3, "expected"). The paper lists five of these as direct links and the rest as indirect, through molecules that were not measured. `details.influence` records which.

| Included edge | Influence | Frozen ANM |
| --- | --- | --- |
| PKA → Jnk | indirect | abstain |
| PKC → Jnk | indirect | wrong |
| PKA → P38 | indirect | correct |
| PKC → P38 | indirect | correct |
| PKA → Akt | indirect | abstain |
| PKA → Erk | indirect | wrong |
| Mek → Erk | direct | wrong |
| PKA → Mek | indirect | wrong |
| PKC → Mek | indirect | abstain |
| Raf → Mek | direct | wrong |
| PKA → Raf | direct | abstain |
| PKC → Raf | indirect | abstain |
| Plcg → PIP2 | direct | wrong |
| PIP3 → PIP2 | direct | wrong |

| Excluded edge | Reason |
| --- | --- |
| PIP3 → Akt | Consensus arc that Sachs et al. did not recover |
| PIP2 → PKC | Consensus arc that Sachs et al. did not recover |
| Plcg → PKC | Consensus arc that Sachs et al. did not recover |
| PIP3 → Plcg | Direction disputed: Sachs et al. inferred Plcg → PIP3 |
| PIP3 → PKA and PKA → PIP3 | Two-way pair in the consensus file |
| PKC → PKA | Reported by Sachs et al., not in the consensus graph |
| Erk → Akt | Reported by Sachs et al. and supported by its siRNA check, not in the consensus graph |

Every consensus edge is either included or excluded above. The builder fails if `GroundTruth.csv` lists an edge that is not accounted for.

## Runtime text

Variable text uses the real protein and phosphorylation site, with the unit "single-cell flow cytometry intensity (arbitrary units)". E1 and E3 therefore show what a model may already know. E2 hides the names, so E1/E3 against E2 measures reliance on prior knowledge. Column order is shuffled with a balanced seeded draw (7 cause-first, 7 cause-second) and recorded in `original_to_runtime_column_order`. Rows keep the published order.

## Frozen ANM check

At 512 rows and threshold 0.001: 2 correct, 7 wrong, 5 abstentions, no flags. Every case expects any of correct, wrong, or abstain, because measured and unmeasured parents, heavy tails, and feedback all affect these pairs. This is a property of the data, not a calibration of the method.

## Rebuild

```bash
uv run python -m causalbridge.discovery.controlled_sources
```

This verifies both source hashes and rewrites `runtime/` and `evaluator/` for Sachs and Causal Chambers.
