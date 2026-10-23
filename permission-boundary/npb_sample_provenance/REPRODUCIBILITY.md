# Reproduce Experiment017 — negative provenance findings

Starting revision: `5fc3a39e2ff52f20bf39c6d59a9784824e69e452`. Runtime/platform, actual dirty starting status, four local refs,72 reachable commits,215 reflog entries and fsck output are in BASELINE_MANIFEST.json. OBJECT_INDEX.json pins the complete then-available3,025-object pool, including87 commits and2,396 blobs. No network lookup/fetch was attempted; this is local evidence. The pinned index prevents the audit's own later commit from contaminating historical searches.

Only Python standard library and installed Git are needed. No model/provider/GPU/training or statistical accuracy analysis. Scripts never select a subset. Output creation is exclusive; do not overwrite saved evidence. No archive extraction occurs. Temporary reproduction outputs are removed automatically only from a new task-owned temporary directory.

## Exact commands from repository root

```sh
python3 permission-boundary/npb_sample_provenance/verify.py
python3 -m unittest discover -s permission-boundary/npb_sample_provenance/tests -v
python3 permission-boundary/npb_sample_provenance/reproduce.py
```

The reproduction script reruns pinned Git-content and structural searches in a disposable directory and requires byte-identical historical_objects.json, CORPUS_IDENTIFIERS.json and structural_scan.json. evidence/history_reproduction.json retains the actual observed commands, exit codes and matching SHA256s. This is search reproducibility, **not two independent reconstruction implementations**.

Original evidence creation commands:

```sh
python3 permission-boundary/npb_sample_provenance/scan_history.py --output-dir permission-boundary/npb_sample_provenance/evidence
python3 permission-boundary/npb_sample_provenance/scan_local.py --output permission-boundary/npb_sample_provenance/evidence/local_search.json
python3 permission-boundary/npb_sample_provenance/scan_structure.py
```

Those destinations now exist; commands correctly refuse to overwrite them. For a new supplementary local scan use a new /tmp output filename. Live .omx metadata and filesystem availability may differ; its old observation is hashed, not claimed immutable or exactly reproducible later. Historical Git/identity scans use pinned inputs and are reproduced independently of such local drift.

The eight new tests check historical references, line/content hashes, ancestry, corpus identity, template emptiness, source-only structure recognition, source-only keyword false positives, nonextracting archive traversal and undated-blob caution. Applicability for56 cardinality/reconstruction/selected packets is explicitly absent under outcomeC, never supplied by a new sample.

checks.json retains all six existing suite commands (106 passing), the new eight-test suite, predecessor default verification and the failed predecessor --local-history invocation. The integrated suite uses its documented `PYTHONPATH=..` from permission-boundary. The old strict inventory check fails after a new sibling study is added; all867 old byte hashes/25 old payload checksums pass separately. No historical script or guarantee is changed to hide that limitation.

SHA256SUMS covers all new payloads except itself and CHANGED_FILES.txt. The changed-file list covers every committed addition including those manifests. New verify.py checks coverage and existing referenced Git objects. Unreachable objects may later be garbage-collected; that would create an explicit reproduction gap. The relevant unattached proposal is retained byte-for-byte with its Git ID/SHA256 and unknown chronology, without inventing an archival date.

Search limits: binary/non-UTF8 content not semantically decoded; archive members over2MB, nonregular entries and nested interiors skipped; indirect JSON/JSONL/CSV/TSV parsing of plain Git blobs bounded at2MB and exact field names; archive members receive raw keyword/known-ID checks rather than recursive source-only JSON matching; arbitrary encodings/field aliases/YAML structures not semantically reconstructed; credential-like and dependency directories excluded locally. Raw text keywords and existing IDs cover additional formats. All counts and exclusions are explicit. No outside-repository or unavailable remote evidence is ruled out.
