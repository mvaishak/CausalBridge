# Track B commit and push readiness

December 9, 2026. **The scientific consolidation is ready for review. The entire working tree is not ready to commit or push as-is.** No commit, push, implementation edit, API inference or new scientific experiment was performed in this assessment.

## Branch and checker status

The active checkout is `codex/controlled-gpt-integration-pilot-20261208` at `0d9b614173bb05b7d622e1495f6f6d81a1169722`. Its HEAD exactly equals fetched `origin/codex/scientific-consolidation-20261122`, with zero commits of divergence. Thus the local changes have a current integration base. The separately named local `codex/scientific-consolidation-20261122` branch is 20 commits behind its remote; don't use that stale local pointer for publication without updating it appropriately.

All published branch heads and 28 PR heads were fetched and compared. No absent commit changes the native Track B checker, bindings or direction schemas. Checker 0.3 is already incorporated in scientific-consolidation. This is separate from merging the consolidation branch into main; no such merge is authorized or claimed.

## Verified current evidence

| Check | Result | Scope |
| --- | --- | --- |
| Latest baseline inner manifest | 1,395 entries match | Original local archive directory unchanged |
| Baseline outer archive | Published local manifest hash and size match; all 1,396 file members match the directory | Original archive identity, not publication sanitization |
| Baseline source guard on merged HEAD | Blocked: five acquisition-time sources differ; all 81 archived source hashes match their freeze | Saved results and source snapshots intact; current-checkout replay isn't certified |
| Cached-routing manifest | 17 entries match | Original selection and derived analysis unchanged |
| Checker replay manifest | 12 entries match | Original script, report, decisions and derived contexts unchanged |
| Pilot manifest | 227 entries match | Original pilot remains unchanged |
| Local implementation/test lint and formatting | Pass for nine relevant files, including checker adapter | No implementation edits made to obtain this result |
| Bounded software tests | 144 passed, three excluded under socket/ANM execution prohibitions | No new model inference or fit. Fit-producing tests deliberately excluded. An initial selection reached one fit-producing test; the guard blocked it before fitting, then it was excluded. This wasn't an implementation regression. |
| Historical full suite | Saved baseline log: 1,328 passed, four live tests deselected | Historical execution evidence; not a newly run full-suite result |
| Whitespace | `git diff --check` passes | Existing tracked changes |
| Untracked candidate scan | 2,181 files scanned before adding consolidation files; 18 pattern findings | Findings classified as matches inside provider-encrypted reasoning, including duplicated archive members, rather than demonstrated credentials. Raw JSON `body` strings require decoding to inspect these fields. |

No untracked individual file exceeds 50 MiB. The baseline is about 31 MB of file bytes uncompressed and 5.2 MB archived; committing both forms creates unnecessary duplication unless a documented workflow requires it. Absence of an oversized file doesn't establish complete publication readiness.

## Focused contribution set

These groups describe a later reviewable commit plan. Nothing has been staged.

| Group | Include in focused review | Remaining action before publication |
| --- | --- | --- |
| Native GPT support | Changes to `src/causalbridge/llm/responses_adapter.py`, `evaluation/scoring.py`; new `controlled_pilot.py`, `controlled_baselines.py`; three corresponding tests; `scripts/report_controlled_baselines.py` | Review the bounded schema bridge, scheduled denominators, failure preservation and cache-write accounting as implementation changes, separately from scientific claims. Preserve executed source snapshots. |
| Completed native baseline | A publication derivative of the original archive, companion original/derivative hashes, protocol/freeze/reuse/usage/results and necessary original pilot dependencies | The current archive contains 196 provider-encrypted reasoning entries. Follow the already-established hosted publication convention: omit only these fields in a separately named derivative, retain original body/field hashes, and preserve all outputs, usage, response identities and local originals. This packaging wasn't performed here. Never rewrite original manifests to bless altered originals. |
| Cached routing and checker | The two new artifact directories, scripts, reports, source-response identities, derived contexts, validation and manifests | Verify from the actual publication layout. If the raw baseline is distributed as an archive, document extraction and preserve paths expected by scripts. The checker projection must remain labeled as derived context. |
| Consolidation | New final narrative, reproducibility index, readiness assessment, 35-row table and evidence audit; additive research-index link | Review claims/table consistency and local links. Keep historical submitted report/slides unchanged. |

The old hosted cue/ablation loose raw directories, cross-model pilot and expanded source snapshots are mostly already represented by tracked publication bundles. Don't add them indiscriminately. Their local raw provider responses contain encrypted reasoning and their addition would duplicate acquisition records. The three untracked Vaishak presentation files are a separate deliverable; they aren't needed for a focused scientific contribution and haven't been revised against this final consolidation.

The two new planning files and pre-execution review can accompany the baseline provenance if desired, but must retain their historical status. Avoid presenting plans as completed outcomes.

## Concrete blockers to an immediate push

1. **Publication artifact selection is unfinished.** The native baseline raw archive and loose raw copies are not yet in the publication form established by the older hosted bundles. The scanner would fail if they were added wholesale. All observed key-pattern findings were inside ciphertext; this is not evidence of an API-key leak. Resolve packaging in a derivative rather than relaxing the scanner or changing originals.
2. **Clean-checkout replay is not yet verified for the chosen layout and source state.** Current tests and scripts expect local baseline/pilot directories. The native baseline `verify` command also blocks on five frozen-source mismatches in the merged tree: `src/causalbridge/cli.py`, `llm/api_client.py`, `llm/parser.py`, `llm/tool_planner.py` and `pipeline.py` (the last four under `src/causalbridge/`). All five match current HEAD, so these aren't new local implementation edits. All 81 source snapshots still match the acquisition freeze, including the unchanged native checker. A focused publication must provide the required original artifacts and a documented isolated source-snapshot replay environment. Don't change frozen hashes or claim a fresh clone works before checking the actual candidate tree.
3. **The commit boundary hasn't been selected.** Three tracked implementation files are modified, and thousands of untracked files include required results, duplicated raw exports and unrelated presentation files. A blanket `git add .` is unsuitable. Use an explicit path list after packaging and review.

After those steps, run the relevant offline checks on the exact candidate tree, inspect the staged diff and recursive publication scan, and then seek the user's instruction to commit/push. No new scientific experiment, threshold change, checker redesign or additional model is required.

## Separate historical main-merge limitation

The November consolidation's strict ANM decision-audit reproduction gate remains documented as NOT VERIFIED, with unchanged categorical results but different comparison flags. This assessment doesn't close that gate or authorize merging PR #22 into main. It also doesn't make that unresolved historical numerical issue a reason to suppress the current saved-output results. A focused contribution can preserve the limitation explicitly while being reviewed for scientific-consolidation.
