# Completed Track B publication

This archive contains the completed native GPT baseline, its original ten-case pilot, cached reliability routing, checker replay and consolidated result tables. It contains no new experiment. The [scientific consolidation](../../docs/research/track-b-final-consolidation-20261209.md) explains the findings and limitations.

Run from a checkout of this contribution with the project's dependencies installed:

```sh
PYTHONPATH=src python -m causalbridge.evaluation.track_b_publication replay \
  --output /tmp/track-b-replay-new
```

Use a fresh output directory. No API key or network connection is needed. The command verifies and extracts the archive in a temporary directory, restores the exact acquisition-time source snapshot there, and reproduces the baseline metrics, cached routing and native checker decisions. Network sockets, API generation and ANM fitting are prohibited during replay. The active checkout, Track A implementation and original records are untouched.

The code and repository checkout are trusted inputs. Before restoring or importing archived Python, replay requires the archive to match the hash pinned in that checkout's publication manifest. An alternate `--publication` location is accepted only for a byte-identical copy. The runtime prohibitions prevent accidental inference or fitting; they aren't a sandbox for arbitrary Python archives.

The replay produces `summary.json`, baseline/routing metrics and the eight checker output files. The checker files must match their saved counterparts byte-for-byte. All five policy conditions are reconstructed from the replayed baseline outputs and frozen screening actions; counts, failures, policy abstentions, control violations and rates must all match. The original common schema and binding failures stay failures.

## Publication identity

`run-records.tar.gz` has 1,667 files. The outer `archive-manifest.json` records its hash and size. The inner `_publication/SHA256SUMS.json` verifies published bytes. Original experimental manifests remain unchanged inside the archive.

Only `body.output[i].encrypted_content` is omitted from 216 provider-native response files (196 completed-baseline records and 20 pilot records, including duplicated responses). `_publication/ledger.json` records each original file hash, published file hash, omitted-field path, byte count and field hash. Requests, response IDs, visible output text, usage, predictions, evidence, labels, failures, configurations and scientific results are retained. All other file bytes are preserved. Untouched original ciphertext stays in the user's local records and isn't recoverable from this publication.

For a redacted response, the replay verifies its published bytes and resolves historical parent references through the ledger's recorded original identity. This is explicitly a provenance mapping, not a claim that the omitted original bytes have been reconstructed. Unchanged files use actual byte hashes. The frozen source/input guards aren't edited. This publication adapter doesn't change the production checker or scientific policy.

The original local baseline archive is separately identified by SHA-256 `310987ecb356052b529439500b5ef4266cc6343b3f6f1a9df01f27c5fa827e14`. Its bytes were not changed or committed here. The new archive is a named publication derivative, following the existing hosted-study publication convention.

## Inspection and scope

Archive members retain their original repository-relative paths under `artifacts/`. They include the original scripts and source snapshots, so older commands printed in frozen reports remain historical. Prefer the replay command above for this publication layout. It doesn't require loose local raw directories, a source rollback, modified frozen hashes or new inference.

The baseline contains 196 actual API response cells, including 20 pilot reuses and 176 additional calls. Routing selects 19 E3 and 79 E4 archived responses. The checker evaluates 113 unique eligible responses across two overlapping configurations. These are dependent views of the saved responses, not three independent model runs.

The archive also retains the earlier readiness assessment and validation records as historical documents. The [publication verification](../../docs/reviews/track-b-publication-verification-20261209.md) records the checks on the current contribution.
