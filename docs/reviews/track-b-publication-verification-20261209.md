# Track B publication verification

December 9, 2026. This is the publication follow-up to the [earlier readiness assessment](track-b-publication-readiness-20261209.md). Its scientific results, freeze files and original local records remain unchanged.

## Publication changes

The contribution uses dedicated branch `codex/track-b-publication-20261209`, starting from fetched scientific-consolidation at `0d9b614`. It includes the completed native GPT implementation support, a separate publication archive, an offline replay adapter, tests and the final research documents. It doesn't modify Track A, ANM settings, screening rules or checker behavior.

The existing local baseline/pilot directories and original archive are preserved. The new archive omits only provider-encrypted reasoning fields and has its own manifest and omission ledger. Historical manifests retain their original hashes. Published file hashes are checked separately; original response identities remain available for lineage comparisons without pretending that the ciphertext can be reconstructed.

The replay source issue is resolved by restoring all 81 acquisition-time sources inside a temporary tree. The original five drifted files are never overwritten in the active checkout. The adapter runs original baseline source checks and saved-output analysis there. Its publication boundary resolves only declared, hash-verified omissions to their original identities. Original frozen implementations and manifests aren't edited.

Replay also verifies the cached policy's consumed-input hashes, original routing selections and selected responses. It independently constructs all five conditions from replayed baseline outputs and frozen screening actions, then compares every policy metric, including counts, failures, policy abstentions and control violations. It runs the unchanged checker on the original evidence/prediction pairs and compares all eight saved checker output files exactly. It prohibits sockets, API generation and ANM execution. No experiment or fit is needed.

Before extracting executable source, replay requires the archive to match the publication manifest in the trusted checkout. Alternate archive locations must contain the same bytes. These runtime prohibitions aren't a security sandbox for arbitrary archived Python.

The bounded schema bridge, scheduled-case scorer and cache-write accounting changes were already used in the completed baseline. Their executed versions remain in the source snapshots. Publication adds no model, threshold, condition or retry. One existing test fixture now reads the publication archive instead of depending on a loose local raw pilot directory; its original test source is preserved in the acquisition snapshot and a local pre-edit backup.

## Verification scope

- Publication tests cover removal of only ciphertext, unchanged ordinary native bytes, archive round trip, source preservation, overwrite refusal, outer-hash tampering, traversal rejection, trusted-archive pinning, independently derived policy counts and complete frozen-source replay.
- The replay reproduces all baseline category metrics, all five cached-policy condition metrics and all eight checker output files. Four upstream E4 binding failures remain failures, with no checker credit.
- The existing bounded offline suite plus publication tests passes with network and ANM execution prohibited. Three fit-producing tests are excluded to honor the no-new-experiment scope. Historical full-suite output remains available in the original baseline archive; it isn't presented as a new run.
- Lint, formatting, whitespace, recursive credential scanning, exact clean-export verification and latest-target ancestry are checked on the selected publication files before the branch is pushed. The accompanying `verification.json` records final counts and results.

## Remaining limits

This resolves packaging and replay access, rather than improving scientific performance. Tool evidence still propagates wrong ANM preferences; routing has an error/utility trade-off; the checker prevents no current wrong direction or control violation and rejects one correct routed answer. Reconstructed contexts remain derived replay inputs, not contemporaneous runner receipts.

The omitted ciphertext is not independently available in the public archive. References, opened labels, dependence, mutable hosted aliases and the older unresolved strict numerical ANM replay gate retain their existing limitations. The branch is prepared for review against scientific-consolidation. It doesn't authorize merging into that branch or main.
