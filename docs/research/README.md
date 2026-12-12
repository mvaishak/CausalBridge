# CausalBridge research index

December 10, 2026: `main` is the authoritative branch. It contains the scientific
consolidation through PR #30 (the Track A model-alone runs), including the [hosted Track A results](../../artifacts/track-a-hosted/README.md)
and the Track B publication below. The [submitted final report](../../final-report/v5/report.pdf) and the top of the [results summary](results-summary.md) give the final numbers. Start new development from `origin/main`;
branch names and commit hashes in dated records retain their historical meaning.

Publication follow-up: the [completed Track B publication](../../artifacts/track-b-publication-20261209-01/README.md) provides one offline replay command and a separate archive with explicit omission hashes. See the [publication verification](../reviews/track-b-publication-verification-20261209.md) for resolution of the earlier packaging and source-state issues. Historical reports and readiness records remain unchanged.

December 9 update: the [final Track B scientific consolidation](track-b-final-consolidation-20261209.md) incorporates the completed native GPT baseline, cached reliability-policy composition and deterministic checker replay. Use its [reproducibility index](track-b-reproducibility-index-20261209.md) and [commit/push readiness assessment](../reviews/track-b-publication-readiness-20261209.md) for the current status. Earlier “prepared” and “handoff pending” entries below and in dated reports retain their historical scope.

This is the entry point for final DSC-261 writing. The frozen [final report](../../report/CausalBridge-final.md), [PDF](../../report/CausalBridge-final.pdf), and [presentation](../../presentation/CausalBridge-final.pptx) remain the submitted Track A/Track B account. Later studies are separate exploratory follow-ups. Read the [experiment registry](experiment-registry.md) before comparing results across protocols.

| Topic | Start here | Status |
| --- | --- | --- |
| Research aims and changes | [Questions](research-questions.md), [chronology](project-chronology.md) | Historical and current |
| Track A live graph benchmark | [Evaluation](../reviews/final-track-a-evaluation.md) | Completed |
| Track B original pilot and ANM | [Pilot](../reviews/final-track-b-evaluation.md), [ANM](../reviews/final-anm-analysis.md) | Completed exploratory |
| Integrated 38-pair Track B | [Evaluation](../reviews/final-track-b-integrated-38.md) | Completed exploratory, opened labels |
| Thinking ablation | [Report](../reviews/qwen3-thinking-ablation-8192-4096-01.md) | Completed exploratory |
| Diagnostic following v1/v2/v3 | [Protocols](../experiments/diagnostic-investigation-v1.md), [v2](../experiments/diagnostic-investigation-v2.md), [v3](../experiments/diagnostic-investigation-v3.md); [v3 frozen live archive](../../artifacts/diagnostic-v3/cue-investigation-v3-7d4a408-complete-01.tar.gz) | V1/v2 failed gates; v3 completed exploratory |
| ANM mechanism and failure investigation | [Synthesis](../reviews/anm-diagnosis-summary.md) | Completed exploratory |
| Controlled mechanisms, Sachs CD3/CD28 and Causal Chambers suites | [Suites](../experiments/controlled-mechanisms-v1.md), [benchmarks](../experiments/observational-benchmarks.md) | Prepared; frozen ANM checked, no model calls |
| Synthetic counterfactual cue protocol | [Protocol](../experiments/diagnostic-counterfactual-study-v1.md) | Prepared, no verified live run |

See [results](results-summary.md), [limitations](limitations.md), [branch and experimental provenance](branch-provenance.md), the [file-level integration manifest](../reviews/scientific-integration-manifest.md), and the [consolidation verification report](../reviews/research-consolidation-report.md). The original [lineage audit](../reviews/branch-lineage-and-provenance-audit.md) must be read with its [v3 correction](../reviews/branch-lineage-provenance-reconciliation.md); the former's unexecuted-v3 claim is superseded.

## Hosted follow-ups and offline reuse

The [registry](experiment-registry.md) and [results summary](results-summary.md) include
the completed controlled-cue and semantic/numeric ablation studies. Frozen records follow
the existing `run-records.tar.gz` plus SHA-256 manifest convention.
[Hosted API study notes](hosted-api-studies-2026-12-08.md)
explain the endpoint distinction and key precedence. No API calls are needed for replay:

```bash
uv run python -m causalbridge.evaluation.hosted_replay --output runs/hosted-replay
```

The [Grok comparison](../../artifacts/grok-replication-20261208-01/report.md) repeats
the 85 cue cells and 34 new evidence cells using Arunima's profile.
Run `uv run python -m causalbridge.evaluation.grok_replay --output runs/grok-replay`
for offline native-output, GPT-input, reuse and scoring checks.

The [Grok default-reasoning repeat](../../artifacts/grok-reasoning-replication-20261208-01/report.md)
adds the fifth configuration. Replay it offline with
`uv run python -m causalbridge.evaluation.grok_replay --reasoning --output runs/grok-on-replay`.
The preceding GPT and Grok-off replay commands and archives remain unchanged.
