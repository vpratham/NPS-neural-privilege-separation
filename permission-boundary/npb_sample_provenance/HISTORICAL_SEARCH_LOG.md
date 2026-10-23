# Search log — available evidence, not universal absence

Baseline: `5fc3a39e2ff52f20bf39c6d59a9784824e69e452`. The working tree was **not clean**: two modified tracked files and existing unpublished research/support files. The audit did not stash, reset or commit those changes. BASELINE_MANIFEST.json pins their existing contents and records the actual status.

## Inventory and search performed

| Surface | Actual coverage | Saved evidence |
| --- | --- | --- |
| Local refs | main, neuralFirewallV2, origin/main, origin/neuralFirewallV2; no tag refs; 72 reachable commits; non-shallow | BASELINE_MANIFEST.json |
| Reflogs | 215 entries; 12 additional reachable-from-reflog commits beyond current refs | BASELINE_MANIFEST.json |
| All available objects | 3,025 objects: 87 commits, 542 trees, 2,396 blobs | OBJECT_INDEX.json |
| Unreachable history | 15 commits total beyond refs, including three stash-style snapshots; all 87 commit trees inspected | evidence/historical_objects.json |
| Blob content | 501,521,153 bytes read/hashed; 2,208 UTF-8 non-NUL blobs searched, 188 binary/undecodable blobs classified | evidence/historical_objects.json |
| Historical archives | 37 archive blob versions; 2,859 member names; 1,730 eligible text members searched | evidence/historical_objects.json |
| Indirect source-only structure | 2,204 UTF-8 blobs <=2MB; recursive JSON, linewise JSONL, CSV/TSV exact question/document matching | evidence/structural_scan.json |
| Local supplementary files | 3,187 files inventoried, including ignored/untracked content; 38 file-content skips | evidence/local_search.json |
| Current archives | 41 archives; 3,565 member names; 2,441 eligible text members searched | evidence/local_search.json |
| Deleted/renamed paths | All available commit objects supplied to Git rename/deletion history; no target-package deletion/rename found | evidence/file_transitions.json |

`git fsck --full --no-reflogs --unreachable` exited 0 and revealed additional objects; its full output is retained. Neither --lost-found nor any ref mutation was used. Objects without a commit/path are still content-searched; 24 blob objects lack a path in the inspected commit trees. This includes an undated draft of the proposal, preserved explicitly as supporting evidence.

## Terms and indirect matching

The scanner searches bare numeric56, explicit56-unit/source/example/record/item wording, annotation/adjudication/frozen subset, sample membership/selection, stratified sample, annotation packet and human annotation. Exact regexes and all per-blob counts are saved. Bare56 hits occur in 255 blobs; explicit56-unit-style hits in14; subset/membership wording in12; annotation-material wording in35. Numerical coincidences are not sample evidence.

Known identifier search resolves existing nominal record IDs, both original opaque-ID schemes and exact source-text SHA256s against the complete 428-source catalog. No text blob contains a candidate set of exactly56 resolved sources. Recursive source-only structure matching likewise finds zero56-source candidates. This does not prove recovery under arbitrary undocumented encodings. Broad matches were reviewed; only the committed proposal, its unattached draft and later blocked-study material are relevant to this membership question.

The archive searches find no explicit56 proposal, exactly56 identifier candidate or target-study artifact. No archive-open errors or encrypted entries were observed. Oversized member content and opaque binary content are not silently treated as searched text.

All Python/YAML/TOML/INI/CFG blobs with standalone56 were separately inspected: three blobs represent one unrelated older56-generation budget and the later blocked-validator/tests. Their exact lines and hashes are in evidence/numeric_code_hits.json. A software-test list of56 integers is not an authenticated source membership list. Source-only structural parsing covers plain Git text blobs; eligible archive members receive raw keyword/known-ID search rather than recursive JSON-field matching.

## Limits and failures retained

No remote fetch, external transcript search, outside-repository access or credential inspection occurred. Current remote-tracking refs may be stale. Non-UTF8/NUL content is hashed but not semantically decoded; historical archive content over2MB, nonregular entries and nested archive interiors are not recursively decoded. Current local scan skips21 oversized nonarchives and17 symlink/credential-like filenames; dependency/runtime configuration directories are excluded as listed in its payload. Live .omx metadata is supporting contemporaneous context, not timestamp authority; previews are truncated and do not provide IDs.

The predecessor's `--local-history` verifier exits2 after this new directory is created, because it requires its old directory inventory to contain no later additions. Its default verification passes; direct checks verify all867 original files plus25 payload hashes unchanged. Both commands and the inventory failure are retained in checks.json. No old verifier was patched to hide the failure.

Reproduction of the pinned historical and structural scans is separate from the mutable local scan; see REPRODUCIBILITY.md. Negative findings apply to this specified evidence scope only.
