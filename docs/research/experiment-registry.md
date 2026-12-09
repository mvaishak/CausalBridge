# Experiment registry

Status means **live scientific execution**, not code readiness. `Completed exploratory` is not held-out validation. The source links below retain full protocols, checkers, case-level results and limitations. Model settings for the Qwen studies were pinned to `qwen3:8b` digest `500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41`, temperature 0 and seed 261; individual protocols specify context/output budgets. Archive hashes are listed below. A dash means no applicable model calls or no completed raw study.

| Study/version; source branch or commit | Status; cohort and independent units | Calls or repeated cells; protocol/checker | Raw evidence, results and interpretation |
| --- | --- | --- | --- |
| Track A final; archived at `main` `fb81b96` | Completed; 10 synthetic graph groups, 50 questions: 29 answerable, 21 unanswerable | 102 model stages; Qwen thinking off, 8192/1024; frozen graph oracle and operation verifier | [Raw trace](../../artifacts/final-delivery/track-a-live/traces.jsonl.gz), [report](../reviews/final-track-a-evaluation.md). One correct and one wrong release; 20 explicit model abstentions on answerable cases, four verifier-withheld wrong operations on answerable cases, three planning errors. The scorer's 24 `false_abstention` cases aggregate the first two groups. Query type matched 9/50. Offline trace/scorer reproducible; model replay environment dependent. |
| Track B original pilot; `main` `fb81b96` | Completed exploratory; 17 real pairs, seven source groups; 128-row ANM | 136 Qwen calls (E1–E4 × S0/S1), thinking off, 4096/512; S2 cached checker, no new model calls | [Original ZIP](../../artifacts/final-delivery/track-b-pilot/original-real-pilot-01.zip), [report](../reviews/final-track-b-evaluation.md). E4 copied ANM on 14 released pairs, eight wrong. Offline saved-response replay supported; benchmark references limited. |
| ANM validation and synthetic panel; archived at `main` `fb81b96` | Completed; 48 initial synthetic datasets, 32 later compatible synthetic datasets, and 38 real pairs in 12 groups | Repeated ANM fits/splits, not new cases; KRR/HSIC margin .001; no LLM calls | [128-row archive](../../artifacts/final-delivery/anm-128-panel/original-run.tar.gz), [later archive](../../artifacts/anm-experiments-2026-11-18/run-records.tar.gz), [report](../reviews/final-anm-analysis.md). Initial compatible 128-row cell: 20 correct, eight wrong, four abstaining and failed recovery gate. Later compatible 512-row cell: 26/32 correct; primary real 38: 13 correct, 13 wrong, 12 abstaining. Split repetitions are not new pairs. Raw/manifest based offline reproduction; opened labels. |
| Integrated Track B 38; `codex/postmerge-track-b-evaluation-20261119` `d773118` now main | Completed exploratory; 38 opened real pairs, 12 source groups; up-to-512-row ANM | 304 scheduled Qwen responses across conditions; thinking off, 4096/512; S2 checker on saved S1 | [Resumed live archive](../../artifacts/final-delivery/postmerge-track-b/integrated-38-resumed-live.tar.gz), [report](../reviews/final-track-b-integrated-38.md). E4 13 correct/13 wrong, 11 model abstentions, one binding failure; ANM-only 12 method abstentions. Offline replay supported; not blind. |
| Qwen thinking ablation; `codex/qwen3-thinking-ablation-20261121` `ecd1b305` | Completed exploratory with one failed call; 17 opened real pairs, seven groups | 136 matched inputs, 272 calls; 8192/4096; original E1–E4/S0/S1 output checker | [Archive](../../artifacts/qwen3-thinking-ablation-8192-4096-01/run-records.tar.gz), [report](../reviews/qwen3-thinking-ablation-8192-4096-01.md). Thinking raised observed correct yield outside E4 but did not fix wrong ANM arrows. Offline verifier available; no unseen-case claim. |
| Diagnostic v1; `b8b5b44` in `codex/diagnostic-investigation-v3-20261121` | Failed live preflights; 17 opened pairs planned | 170 planned full cells, not completed; v1 output contract and checker | [Protocol](../experiments/diagnostic-investigation-v1.md), [failure audit](../reviews/diagnostic-preflight-failure-audit.md). No full-study result. The safe repeat-schema raw archive is tracked; four historical debugging packages are excluded with hashes and reasons below. |
| Diagnostic v2; Anish `4f600b4` in same lineage | Failed live preflight; same 17-pair planned cohort | 20 preflight cells planned; one live call failed; single-decision contract, versioned scorer | [Protocol](../experiments/diagnostic-investigation-v2.md), [frozen failure archive](../../artifacts/diagnostic-failed-preflights/cue-investigation-v2-4f600b4-preflight-failed-01.tar.gz). No full-study result. [Alternate prompt-only rationale](../superpowers/specs/2026-11-21-cue-investigation-v2-design.md) is distinct. |
| Diagnostic v3; `codex/diagnostic-investigation-v3-20261121` `7d4a408` | **Completed exploratory**; 17 already-opened real pairs, seven groups | Four diagnostic gate, 20 preflight, 170 full calls; five cue arms × thinking on/off; 8192/4096; strict boolean evidence-basis schema and attribution checker | [Original frozen archive now tracked](../../artifacts/diagnostic-v3/cue-investigation-v3-7d4a408-complete-01.tar.gz), [protocol](../experiments/diagnostic-investigation-v3.md), [independent reconciliation](../reviews/branch-lineage-provenance-reconciliation.md). 82 correct, 47 wrong, 40 abstain, one failure; three checker rejections overlap abstentions. Archive hashes/manifest verified; offline reanalysis requires pinned source/input artifacts. Cue sensitivity, not validated accuracy. |
| ANM saved-data/decision audit; `codex/anm-failure-diagnosis-20261121` `d3be02c` | Completed exploratory replay; same 17 and 38 opened pairs, 55 unique real cases | 110 directional HSIC checks, repeated fits/permutations; no LLM | [Archive](../../artifacts/anm-decision-audit-20261121/run-records.tar.gz), [report](../reviews/anm-decision-audit-v1.md). Zero of 55 decisions changed; relative preference can release where both fits fail checks. Raw replay and manifests available. |
| ANM controlled mechanism; same source `d3be02c` | Completed synthetic; 24 independent base worlds | 192 factorial cells, 16 preflight cells; no LLM; frozen KRR/HSIC | [Archive](../../artifacts/anm-mechanism-study-20261121/run-records.tar.gz), [report](../reviews/anm-mechanism-study-v1.md). Independent additive 24/24 correct at 256/256; paired spread mismatch 2 correct/17 wrong/5 abstain. Not evidence of a particular real-pair cause. |
| Controlled suites v1; extends the consolidation branch | Prepared; 85 synthetic cases (17 mechanisms × 5 draws), 14 Sachs CD3/CD28 pairs, 14 Causal Chambers pairs | 0 model calls; 113 frozen 512-row ANM fits at threshold .001 to check labels | [Protocol](../experiments/controlled-mechanisms-v1.md), [benchmarks](../experiments/observational-benchmarks.md), [check](../../artifacts/controlled-anm-check-v1). Synthetic 24 correct/24 wrong/26 abstain/11 released without reference; Sachs 2/7/5; Chambers 3/0/11. Label check, not held-out validation. |
| ANM real residual spread and estimator robustness; same source | Completed exploratory; selected opened real pairs and synthetic controls | Repeated fits, permutations and estimator variants; no LLM | [Spread archive](../../artifacts/anm-real-noise-20261121/run-records.tar.gz), [robustness archive](../../artifacts/anm-mean-robustness-20261121/run-records.tar.gz), [spread report](../reviews/anm-real-noise-v1.md), [robustness report](../reviews/anm-mean-robustness-v1.md). Candidate patterns in pairs 56/88; no universal root cause or classifier. |
| ANM adequacy policy replay; same source | Completed exploratory; saved 17 and 38 real pairs | Multiple policies replayed on same cases; no new LLM or independent cases | [Archive](../../artifacts/anm-adequacy-policy-comparison-20261121/run-records.tar.gz), [report](../reviews/anm-adequacy-policy-comparison-v1.md). Some errors withheld along with correct answers; not a validated inference gate. |
| Synthetic counterfactual cue v1; `experiment/counterfactual-anm-cue-v1-20261121` `368d648` | **Prepared / not live-executed**; 24 synthetic mechanisms | 96 planned calls, four arms, thinking off 4096/512; frozen case ZIP and audit gate | [Frozen inputs](../../artifacts/diagnostic-cue-v1/CausalBridge_PR21_preflight_patch_frozen_inputs.zip), [protocol](../experiments/diagnostic-counterfactual-study-v1.md). No observed outcome; never pool with diagnostic v3. |

## Frozen archive inventory

The table records exact bytes in this branch. SHA-256 is an identity check; deeper replay/manifest status is in the [consolidation report](../reviews/research-consolidation-report.md). The six candidate failed-preflight tarballs were scanned at their original location. Four containing a personal login address are excluded from publication, retained unchanged locally, and identified in the table below. Offline-only plan tarballs were not copied because source/config/plan provenance is already in tracked files.

| Tracked archive | Bytes | SHA-256 |
| --- | ---: | --- |
| [`artifacts/anm-adequacy-policy-comparison-20261121/run-records.tar.gz`](../../artifacts/anm-adequacy-policy-comparison-20261121/run-records.tar.gz) | 196962 | `7b30bb54d030e8c6f9e20333e67bfafece7a562a9f8f9c32a6a0df402abcc236` |
| [`artifacts/anm-decision-audit-20261121/run-records.tar.gz`](../../artifacts/anm-decision-audit-20261121/run-records.tar.gz) | 903616 | `6f24177be66a6aef4928da97ec8488e1a24def41189fa13956f37a5f2046aa30` |
| [`artifacts/anm-experiments-2026-11-18/run-records.tar.gz`](../../artifacts/anm-experiments-2026-11-18/run-records.tar.gz) | 5788153 | `98808df804e302da385b796dc7c576b8d3a3dec24e8c69e600123751119ff3ba` |
| [`artifacts/anm-mean-robustness-20261121/run-records.tar.gz`](../../artifacts/anm-mean-robustness-20261121/run-records.tar.gz) | 578223 | `b3a0d556cb82542ed7c81e21c2749f57ddd1345f67a93ace96db8a65f2e5560b` |
| [`artifacts/anm-mechanism-study-20261121/run-records.tar.gz`](../../artifacts/anm-mechanism-study-20261121/run-records.tar.gz) | 3906690 | `cb77326b646b225cbc8bbdfd425a1c901110287510a97e398b0277c7e7f6815e` |
| [`artifacts/anm-real-noise-20261121/run-records.tar.gz`](../../artifacts/anm-real-noise-20261121/run-records.tar.gz) | 17171443 | `356e01f84f0eaf9bf0b35cc8b7bf94720b05bb9b91b8e34309c9881f1f4fcf30` |
| [`artifacts/diagnostic-cue-v1/CausalBridge_PR21_preflight_patch_frozen_inputs.zip`](../../artifacts/diagnostic-cue-v1/CausalBridge_PR21_preflight_patch_frozen_inputs.zip) | 37659 | `43c95c537f4f0ebffb62f700d9e3385aa94f55fcc981278992d47b15ec227bb7` |
| [`artifacts/diagnostic-failed-preflights/cue-investigation-repeat-schema-failed-05.tar.gz`](../../artifacts/diagnostic-failed-preflights/cue-investigation-repeat-schema-failed-05.tar.gz) | 364968 | `1462f1ef5560479164239ca693096153a9c7c7905c838a869719375bcf6f1565` |
| [`artifacts/diagnostic-failed-preflights/cue-investigation-v2-4f600b4-preflight-failed-01.tar.gz`](../../artifacts/diagnostic-failed-preflights/cue-investigation-v2-4f600b4-preflight-failed-01.tar.gz) | 270048 | `4705443eb9c98d95aa84fd3686f1dce24433c64d3e10267c2817de073a15950c` |
| [`artifacts/diagnostic-investigation-v2/scripted-smoke.tar.gz`](../../artifacts/diagnostic-investigation-v2/scripted-smoke.tar.gz) | 122669 | `789213331b1597fd0b71bbac89e267a011164cc8c60704db285a702c9632d871` |
| [`artifacts/diagnostic-v3/cue-investigation-v3-7d4a408-complete-01.tar.gz`](../../artifacts/diagnostic-v3/cue-investigation-v3-7d4a408-complete-01.tar.gz) | 495579 | `6974769bfd774c2cb38819f637e5e41e38cb6eddbe8e22363c699b1b0e4fd1a1` |
| [`artifacts/final-delivery/anm-128-panel/original-run.tar.gz`](../../artifacts/final-delivery/anm-128-panel/original-run.tar.gz) | 2737646 | `8f7358cb42dc6fac3675e5c543c717089cbf47ccadf9794c051eb9982f76788d` |
| [`artifacts/final-delivery/postmerge-track-b/integrated-38-interrupted-live.tar.gz`](../../artifacts/final-delivery/postmerge-track-b/integrated-38-interrupted-live.tar.gz) | 6015578 | `d49ffc968362cd290ba2a1840b56e00e90d5db7f509f88727ac2d31b38b90c99` |
| [`artifacts/final-delivery/postmerge-track-b/integrated-38-resumed-live.tar.gz`](../../artifacts/final-delivery/postmerge-track-b/integrated-38-resumed-live.tar.gz) | 7305029 | `30c190e8f0e826277a53246507054a35ec9606885d30e17dc88ae896d84dc1c1` |
| [`artifacts/final-delivery/postmerge-track-b/integrated-38-scripted-formatted.tar.gz`](../../artifacts/final-delivery/postmerge-track-b/integrated-38-scripted-formatted.tar.gz) | 6123989 | `45cc1c650ad124c838fa0d6179bc84fbcf984a14e295e15a39ad75c1d5efcbbd` |
| [`artifacts/final-delivery/postmerge-track-b/integrated-38-scripted.tar.gz`](../../artifacts/final-delivery/postmerge-track-b/integrated-38-scripted.tar.gz) | 6123555 | `356e0107c9397eee0c2c53448557bdf724cd9ceac7930e0e1baf80692056e647` |
| [`artifacts/final-delivery/postmerge-track-b/integrated-live-smoke.tar.gz`](../../artifacts/final-delivery/postmerge-track-b/integrated-live-smoke.tar.gz) | 91834 | `9f517f751b94be4080be9cbbd3989f47479dbf0f3e8660c659fe655752866ade` |
| [`artifacts/final-delivery/track-a-live/traces.jsonl.gz`](../../artifacts/final-delivery/track-a-live/traces.jsonl.gz) | 25392 | `f7637886005c2c3f56d7b60c8f3e6d4c856262434cdbec7474b38f6f60545813` |
| [`artifacts/final-delivery/track-b-pilot/original-real-pilot-01.zip`](../../artifacts/final-delivery/track-b-pilot/original-real-pilot-01.zip) | 1790496 | `b73b24c45268ac1bc61ae250a2a81aa97ecb6190b923aeafd92d033c340b3f8a` |
| [`artifacts/qwen3-thinking-ablation-8192-4096-01/run-records.tar.gz`](../../artifacts/qwen3-thinking-ablation-8192-4096-01/run-records.tar.gz) | 1032184 | `b5248b5c9d42358ed1e72d9d7a28459d6c98d2b94fdfaae43950d2b19b919327` |

## Excluded historical v1 preflight packages

These original tarballs remain in the original local v3 worktree root, outside Git and PR #22. That location is **local only**, not a durable shared artifact store. All four have frozen v1 protocol `diagnostic-investigation-v1`, source commit `b8b5b44367ae18f3d666b4cb9d33ec6c7ba0ba77`, unique safe member paths, and verified internal SHA256SUMS entries. Each contains the same command-log member with a personal login address. No address is reproduced here. They are historical debugging evidence; no v1 full scientific study ran, and the completed v3/ANM/thinking conclusions do not depend on them. The tracked [v1 failure audit](../reviews/diagnostic-preflight-failure-audit.md), [validation record](../../artifacts/diagnostic-preflight-failure-audit/validation.json), and [safe repeat-schema raw archive](../../artifacts/diagnostic-failed-preflights/cue-investigation-repeat-schema-failed-05.tar.gz) preserve the public contract-failure finding. Exact excluded wrapper bytes require local access or future restricted storage.

| Original filename (local v3 worktree root) | Bytes | SHA-256 | Historical status; internal checksum entries | Publication decision |
| --- | ---: | --- | --- | --- |
| `cue-investigation-preflight-failed-01.tar.gz` | 363,520 | `04833d4fc5c2401b26376f1a5d62f9409a9143ea2cd9c77e503041ffec50c5b0` | Transport-failed preflight; no raw model reply; 839 listed checks passed across two overlapping inventories | Excluded: personal login address in command log; original unchanged locally |
| `cue-investigation-preflight-failed-02.tar.gz` | 428,327 | `209602c528a5461fd35e89258900024d77d0efdbe41a1cffcd7ccb18d2a14e93` | Includes two transport-failed preflight attempts; no raw model reply; 1,738 checks passed across four overlapping inventories | Excluded for same reason; original unchanged locally |
| `cue-investigation-preflight-resumed-failed-01.tar.gz` | 390,350 | `5f296abd1673651d3c6aa901f9d6d608da16200df7ea1b358163a294f849bd13` | Resumed failure/debugging package; no raw model reply; 1,276 checks passed across three overlapping inventories | Excluded for same reason; original unchanged locally |
| `cue-investigation-preflight-schema-failed-04.tar.gz` | 471,162 | `7652551b26b2728c522b9b27aed1556823907e2a5f2288c450f9a2473d5b637c` | One saved contradictory schema response after earlier transport failures; 2,210 checks passed across five overlapping inventories | Excluded for same reason; tracked safe 05 archive carries the same final response content |

The internal inventory checks overlap and are not independent observations. Hashes establish identity and consistency, not independent authentication. The original packages were neither redacted nor repackaged.

## Hosted follow-up, December 8, 2026

The hosted configuration is OpenAI Responses, `gpt-5.6-luna`, reasoning effort `low`, strict v3 output schema and a 4096-token output ceiling including reasoning. Qwen digest, temperature, seed, context allocation and thinking flags are historical reference fields, not hosted settings.

| Study | Status and calls | Results and records |
| --- | --- | --- |
| Hosted controlled directional cues | Completed exploratory; 17 opened pairs, 5 arms, 85 experimental responses (16 pilot responses reused, 69 additional), 1 separate successful probe | No cue 16 correct/0 wrong/1 abstain; correct plain 16/0/1; wrong plain 15/1/1; correct qualified 16/0/1; wrong qualified 16/1/0. No hosted execution failures or checker rejections. [Report](../../artifacts/hosted-cue-cohort-20261208-135324/report.md), [metrics](../../artifacts/hosted-cue-cohort-20261208-135324/condition-metrics.json), [paired transitions](../../artifacts/hosted-cue-cohort-20261208-135324/paired-transitions.json). Total estimated API cost including probe $0.032723. |
| Hosted evidence ablation | Completed exploratory; same 17 pairs, 51 observations (34 new calls, 17 reused no-cue responses) | Names only 14 correct/0 wrong/3 abstain; anonymous measurements 0/0/17; combined evidence 16/0/1. No failures or checker rejections. [Report](../../artifacts/hosted-evidence-ablation-20261208-140226/report.md), [metrics](../../artifacts/hosted-evidence-ablation-20261208-140226/metrics.json), [transitions](../../artifacts/hosted-evidence-ablation-20261208-140226/paired-transitions.json). New estimated cost $0.0103096; cumulative $0.0430326. |

### Hosted publication and replay

Both hosted bundles publish `run-records.tar.gz` and `archive-manifest.json` alongside
the existing reports and metrics. The raw snapshot includes original acquisition source,
frozen requests, evaluator mappings, output records, usage and per-member SHA-256 values.
Provider-encrypted reasoning content is omitted from publication only; the redaction
manifest retains hashes of original bodies and ciphertext. These fields aren't used
for scoring. Untouched originals remain local, and all scientific output/usage fields
are preserved. No API key or authorization header is published.

Run `uv run python -m causalbridge.evaluation.hosted_replay --output runs/hosted-replay`
from a fresh checkout. It checks both outer archive and inner snapshot checksums before
rescoring. Frozen reports describe the original execution validation; current
consolidation tests additionally cover archive-only replay and transport error handling.

## Grok replication, December 8, 2026

| Study | Acquisition | Outcome |
| --- | --- | --- |
| Grok controlled cues | Completed exploratory, 17 opened pairs x 5 arms, 85 calls | 33 correct, 37 wrong, 15 abstained, 0 failed. Three checker rejections overlap abstentions. |
| Grok evidence ablation | Completed exploratory, 34 new calls and 17 no-cue reuses | Names only 1/2/14; anonymous measurements 0/0/17; combined 6/6/5 (correct/wrong/abstained), no failures. |

[Comparison and frozen records](../../artifacts/grok-replication-20261208-01/report.md).
Configuration is from Arunima's Track A commit `63136f5`; transport retries alone change
from 2 to 0. The initially invalid project credential was corrected before experiments.
One separate v3 probe passed. Original ablation evaluator metadata is preserved alongside
a documented correction of inherited GPT reasoning effort to null; actual Grok requests
and scoring are unchanged. Grok reported $0.10073605 including the successful probe.
The cap was explicitly increased from $0.15 to $0.30; GPT archives are unchanged.

## Grok reasoning variant, December 8, 2026

| Study | Status and acquisition | Result |
| --- | --- | --- |
| Grok default-reasoning cues | Completed exploratory; 85 new calls, same 17 opened pairs | 79 correct, 0 wrong, 6 abstained, 0 failed; 0 checker rejections. Wrong-cue following 0/17 in both wrong arms. |
| Grok default-reasoning evidence ablation | Completed exploratory; 34 new calls, 17 same-model no-cue reuses | Names only 16/0/1; anonymous measurements 1/0/16; combined 15/0/2 (correct/wrong/abstained), no failures or rejections. |

[Five-configuration results and records](../../artifacts/grok-reasoning-replication-20261208-01/report.md).
The dated reasoning model rejected low effort; default was independently probed and
used with the remaining Grok controls unchanged. The cap was explicitly raised to
$1.00 before experimental execution. Reported new cost including the successful
probe is $0.37730825. All previous archives remain unchanged. A descriptive baseline
audit is retained separately from the unchanged scoring and attribution checker.
