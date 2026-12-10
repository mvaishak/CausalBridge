# Track B reproducibility index

December 9, 2026. This index points to saved evidence for the [final consolidation](track-b-final-consolidation-20261209.md). No experiment, API inference, numerical fit or policy tuning was run to prepare it. Commands below describe future offline verification; they were not all executed during this consolidation.

## Current publication replay

The [publication archive](../../artifacts/track-b-publication-20261209-01/README.md) resolves the earlier packaging and source-state issues. From a fresh checkout of the contribution with its dependencies installed, run:

```sh
PYTHONPATH=src python -m causalbridge.evaluation.track_b_publication replay \
  --output /tmp/track-b-replay-new
```

Use a fresh destination. This is the primary supported replay path for the published contribution. It verifies the archive and omission ledger, restores the recorded sources inside a temporary tree, and reproduces baseline metrics, cached routing and checker outputs without API calls or fits. The current Track A implementation and original frozen hashes are unchanged. See the [publication verification](../reviews/track-b-publication-verification-20261209.md) for the clean-export results.

Some paths in the historical inventory below are archive members rather than loose files in a fresh checkout. They are preserved in `artifacts/track-b-publication-20261209-01/run-records.tar.gz`. For example, inspect the saved policy compatibility record without running it:

```sh
tar -xOf artifacts/track-b-publication-20261209-01/run-records.tar.gz \
  artifacts/cached-reliability-routing-20261209-01/compatibility.json
```

## Completed studies and owning records

Paths are relative to the repository root. “Saved replay” means checking/rescoring existing outputs. Regenerating model responses or fitting methods is a different operation and isn't needed to inspect the final conclusions.

| Study | Protocol/result entry point | Frozen/raw records and verification route |
| --- | --- | --- |
| Original Qwen pilot | `docs/reviews/final-track-b-evaluation.md`, `docs/reviews/final-checker-evaluation.md` | `artifacts/final-delivery/track-b-pilot/original-real-pilot-01.zip`; case-level checker audit in `artifacts/final-delivery/track-b-diagnostics/`; historical replay order in `docs/reviews/final-reproducibility.md`. |
| Integrated 38-pair Qwen panel | `docs/reviews/final-track-b-integrated-38.md`, `docs/reviews/final-execution-audit.md` | `artifacts/final-delivery/postmerge-track-b/integrated-38-resumed-live.tar.gz`, separate interrupted archive, integrated analysis and original parent/journal records. Do not include interrupted failures as completed-model outcomes. |
| Qwen thinking ablation | `docs/reviews/qwen3-thinking-ablation-8192-4096-01.md` | `artifacts/qwen3-thinking-ablation-8192-4096-01/run-records.tar.gz`; analysis/transitions and frozen source inside; `scripts/verify_thinking_ablation.py` documents the raw verification. All 272 scheduled responses, including one truncation, remain. |
| Qwen cue v3 | `docs/experiments/diagnostic-investigation-v3.md`, `docs/reviews/branch-lineage-provenance-reconciliation.md` | `artifacts/diagnostic-v3/cue-investigation-v3-7d4a408-complete-01.tar.gz`, SHA-256 `6974769bfd774c2cb38819f637e5e41e38cb6eddbe8e22363c699b1b0e4fd1a1`; immutable source `7d4a408`; full 170 calls distinct from four diagnostic and 20 preflight calls. |
| Failed v1/v2 gates | `docs/reviews/diagnostic-preflight-failure-audit.md`, versioned protocols | `artifacts/diagnostic-failed-preflights/`; excluded original wrappers are identified in `docs/research/experiment-registry.md`. No full v1/v2 causal outcome study is claimed. |
| Hosted GPT cue/ablation | Reports in `artifacts/hosted-cue-cohort-20261208-135324/` and `artifacts/hosted-evidence-ablation-20261208-140226/` | Each has tracked `run-records.tar.gz` and `archive-manifest.json`; archive-only offline command: `python -m causalbridge.evaluation.hosted_replay --output FRESH_DIR`. Publication snapshots intentionally omit provider-encrypted reasoning while preserving hashes and scientific outputs. Loose local originals aren't additional experiments. |
| Grok non-reasoning and default reasoning | Reports in `artifacts/grok-replication-20261208-01/` and `artifacts/grok-reasoning-replication-20261208-01/` | Their compressed archives, outer manifests, inner records, usage and exact within-model reuse links; `python -m causalbridge.evaluation.grok_replay --output FRESH_DIR`, with `--reasoning` for the named reasoning variant. Each has 119 unique experimental acquisitions; combined/no-cue outputs aren't counted twice. |
| ANM validation | `docs/reviews/final-anm-analysis.md`, `docs/anm_synthetic_panel.md` | `artifacts/final-delivery/anm-128-panel/original-run.tar.gz`, `artifacts/anm-experiments-2026-11-18/run-records.tar.gz`. Saved requests/results support historical scoring; sample/split repetitions aren't independent datasets. |
| ANM arithmetic, mechanism, spread and estimator diagnosis | `docs/reviews/anm-diagnosis-summary.md`, linked individual reports | `artifacts/anm-failure-diagnosis-20261121/`, `anm-decision-audit-20261121/`, `anm-mechanism-study-20261121/`, `anm-real-noise-20261121/`, `anm-mean-robustness-20261121/`. Their archives and published summaries preserve outputs. Numerical regeneration can refit or recompute permutations; it isn't a saved-output checksum check. |
| Historical adequacy alternatives | `docs/reviews/anm-adequacy-policy-comparison-v1.md` | `artifacts/anm-adequacy-policy-comparison-20261121/run-records.tar.gz`; saved-policy comparison, not a selected production gate or new model run. |
| Revised suites and reliability policy | `docs/experiments/controlled-mechanisms-v1.md`, `anm-evidence-reliability-policy.md`, `anm-evidence-reliability-results.md`, `sachs-anm-reliability-results.md` | `data/{controlled-mechanisms-v1,sachs-cd3cd28-v1,causal-chambers-lt-v1}/`; `artifacts/controlled-anm-check-v1/`; `artifacts/final-delivery/anm-evidence-reliability-v1/{controlled-mechanisms,sachs,chambers-anm}/bundle/` and `evaluation/`. Runtime inputs and evaluator labels are separate. Policy `prepare` can run diagnostics/fits; don't mistake it for inert inspection. |
| Native GPT ten-case pilot | `artifacts/controlled-gpt-pilot-20261208-01/report.md` | Twenty responses reused exactly in the completed baseline; 227 manifest entries plus the manifest itself. Original pilot cost estimates are preserved; corrected accounting is separate. This pilot isn't an independent validation of its completion cohort. |
| Native GPT completed baseline | `artifacts/controlled-gpt-baselines-20261209-01/report.md` | `artifacts/controlled-gpt-baselines-20261209-01.tar.gz`, outer SHA-256 `310987ecb356052b529439500b5ef4266cc6343b3f6f1a9df01f27c5fa827e14`; 1,395 inner manifest entries. `freeze.json` SHA-256 `887601be96df66de2bc8c64a89180ca231adb219baa29fd07e67a7d7ab97d3e9`. This is the untouched local-original archive, not yet a publication-safe derivative. |
| Cached policy composition | `artifacts/cached-reliability-routing-20261209-01/report.md` | `compatibility.json`, `routing-manifest.json`/CSV, `case-results.json`, `metrics.json`, `validation.json`, 17-entry manifest. Every selected source response/evidence identity remains original; saved p-values/actions are transferred without rerunning tests. |
| Native checker replay | `artifacts/checker-gpt-replay-20261209-01/report.md` | `replay.py`, `results/checks.json`, `derived-contexts.json`, `case-results.json`/CSV, `metrics.json`, `suppressed.json`, validation and source hashes. Checker source SHA-256 `19d932f4d7be58364a1f2bbc9ab02b7252e732917ac060a2cf80b9b5014bbf37`. Contexts are reconstructed from frozen originals, not original runner receipts. |
| Final consolidation | `docs/research/track-b-final-consolidation-20261209.md` | `artifacts/track-b-final-consolidation-20261209-01/`: 35-row metrics JSON/CSV, summary table, input hashes, exact remote/PR-ref audit, readiness evidence and final checksums. This artifact derives tables from saved metrics and adds zero observations. |

The prepared 96-call synthetic counterfactual cue protocol under `artifacts/diagnostic-cue-v1/` has no verified live outcome. It stays a planned protocol, rather than an omitted completed experiment or required missing result.

## Original-source inspection workflow (historical)

The following records the original loose-artifact workflow. Its direct script paths and source-sensitive baseline command aren't the fresh-checkout publication interface. Use the current publication replay above; it supplies the archived files, source state and declared omission handling automatically. Don't call `prepare` or `execute` just to verify results.

1. Check the outer archive hash against its companion manifest and verify member paths before extracting into a fresh directory. Preserve the original local archive; publication derivatives need separate manifests.
2. Check every entry of the inner `SHA256SUMS.json` using SHA-256 of the referenced file bytes. Inspect `freeze.json`, source snapshots, exact requests and provider-native text before trusting aggregate tables.
3. For native baseline read-only verification from its recorded source state, use:

   ```sh
   PYTHONPATH=src .venv/bin/python -m causalbridge.evaluation.controlled_baselines verify \
     --output artifacts/controlled-gpt-baselines-20261209-01
   ```

   `verify` checks saved inputs, source and reuse. It currently fails on merged HEAD: five source files differ from the acquisition freeze (`cli.py`, `llm/api_client.py`, `llm/parser.py`, `llm/tool_planner.py`, `pipeline.py`). All 81 archived source-snapshot hashes match the freeze. Use the recorded source snapshot in an isolated replay tree for this command; don't overwrite the active implementation or edit the freeze. The exact clean-checkout replay arrangement remains a publication task. `prepare` computes missing native fits and `execute` calls a provider; neither belongs in this verification step.

4. To reproduce only cached routing, use fresh destinations, in order:

   ```sh
   python artifacts/cached-reliability-routing-20261209-01/compatibility_check.py \
     --output /tmp/track-b-policy-compatibility-fresh.json
   python artifacts/cached-reliability-routing-20261209-01/analysis.py \
     --compatibility /tmp/track-b-policy-compatibility-fresh.json \
     --output /tmp/track-b-routing-fresh
   ```

   This checks decision-transfer compatibility, not independent recalculation of permutation p-values. Chambers score/card differences remain recorded.

5. To reproduce the unchanged native checker, use:

   ```sh
   PYTHONPATH=src .venv/bin/python artifacts/checker-gpt-replay-20261209-01/replay.py \
     --output /tmp/track-b-checker-fresh
   ```

   It prohibits sockets and ANM execution, refuses overwrite, independently parses original provider text and preserves the four upstream binding failures without checker credit. The two configurations reuse overlapping predictions.

For table-only inspection, read the consolidated CSV alongside its `input-hashes.json`. Every row records its owning metric file. Within each category verify C+W+U+H+F=N, yields C/N and W/N, coverage (C+W)/N, and selective accuracy C/(C+W), undefined at zero release. Controls and stress cases must keep their separate interpretation.

## Reproduction limits

The latest baseline/policy/checker artifacts retain their recorded saved-output audits; this consolidation confirms original artifact checksums, consolidated arithmetic and all 81 archived baseline source hashes. It doesn't certify the current merged checkout as the original acquisition environment: the baseline CLI source guard blocks on the five differences above. Nor does it guarantee that mutable hosted endpoints regenerate identical responses. Full upstream historical datasets aren't all bundled with the old studies, and some source-sensitive replayers need their original snapshot or commit.

The legacy decision-audit numerical rerun changed strict comparison flags without changing original decisions/p-values. Its historical Gate C remains NOT VERIFIED in `docs/reviews/research-consolidation-report.md`; the newer Chambers saved-bandwidth work doesn't, by itself, close that older audit. Scientific reporting can retain this uncertainty without rerunning or rewriting historical results.

The original local baseline archive includes provider-encrypted reasoning fields and remains intact. Its separate publication derivative omits only those fields with an explicit hash ledger, following the older hosted publication convention. Packaging and clean-export replay are now verified through the primary command above. The [earlier readiness assessment](../reviews/track-b-publication-readiness-20261209.md) retains its historical status; the [publication verification](../reviews/track-b-publication-verification-20261209.md) records resolution of those issues.
