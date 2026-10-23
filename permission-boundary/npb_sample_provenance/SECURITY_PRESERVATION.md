# Preservation and scope of security evidence

The current baseline protects **898 existing files**: existing permission-boundary artifacts, root .gitignore and additional frozen runtime dependency paths. All recorded bytes remain unchanged. This includes the preceding preparation's **867-file** historical snapshot. Its **25 payload checksums** and the factorial audit's **50 payload checksums** remain valid. C0/C1/C2, provisional oracle, extractor, validator, host renderer, authorization/broker files, raw datasets/results, protocols and manifests are not edited.

The pre-existing working tree was not clean and remains outside this commit. Only the new npb_sample_provenance directory is staged. Read-only Git commands do not create branches, tags, lost-found files or remote updates. All source identities and copied draft provenance are recorded; no external dependency or third-party implementation is vendored.

All106 existing regression tests pass again; eight new provenance tests pass (**114 total**). Tests use existing CPU/mocked application paths and temporary stores, not new factorial evaluations. The old preparation's default verifier passes. Its --local-history mode exits2 solely because its equality check treats the added audit directory as a changed historical inventory. That compatibility failure is retained; direct original-file hashes and new verification establish unchanged contents without modifying the old test. No claim is made that this command passed.

New application evaluation requests: zero. Experimental model calls: zero. No GPU, weight download, training, annotation or semantic re-scoring study. Archive members and source code are read as data, never imported as executable experiments or extracted to filesystem paths. No new action/disclosure channel is introduced. Existing tested permission guarantees are preserved by byte identity and regression coverage, not newly proved universally secure.

This audit concerns experimental provenance. It does not validate source truth, human status labels, rejection semantics, attack resistance or neural privilege separation. A finite preservation test is not proof of every possible unauthorized effect.
