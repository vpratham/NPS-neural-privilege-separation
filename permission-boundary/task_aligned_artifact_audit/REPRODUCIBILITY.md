# Reproduction and preservation record

Audit date: 2026-10-16. Baseline repository revision: `95c4040bb2a37630ef5de111d2c9aca40c602a7d`. The working tree was already dirty; that revision alone does not identify the previous uncommitted research package. [preservation_before.json](evidence/preservation_before.json) records the initial status and full hashes of 370 protected files, including the prior task-aligned package and existing research evidence.

## Scope of this run

**VERIFIED FACT:** Work comprised repository reading, public-source retrieval, static source inspection, JSON/schema parsing, hash checking and six Markdown reports. Downloaded source code was treated as text. No author benchmark builder, evaluator, attack payload, agent, model or container was executed. No weights or new dependencies were installed. Only this new audit directory was written by the assigned audit lanes.

Prior task-aligned reports were read before the new conclusions. Eight previous checksum manifests covering 207 entries were checked at the start: 186 historical NPB/CIV entries, eight NPB-Neural 2.0 entries and thirteen entries in the preceding task-aligned package. Entries may overlap; 207 is not a count of distinct experiments. Final fresh results are recorded in [verification.json](verification.json).

**SUPPORTED INFERENCE:** Unchanged hashes establish preservation of the snapshotted file bytes. They do not prove the scientific validity of those historical experiments or certify every unsnapshotted file in the repository.

## Source provenance

| Evidence | Exact source/revision and retained retrieval record |
|---|---|
| TAB repository | `Dormant-Neurons/tab@ec95937fc54337e05fdffa707516f32c2b6ac243`; [revision.json](evidence/tab/revision.json), [complete tree](evidence/tab/tree.json), [100 file URLs/hashes/timestamps](evidence/tab/retrievals.json). |
| TAB prebuilt | `symbolorate/tab@abed2e4df268e044491db3ce02f6b6dea6e9500c`; [HF metadata](evidence/tab/hf_metadata.json), [14 file URLs/hashes/timestamps](evidence/tab/hf_retrievals.json), [upstream build manifest](evidence/tab/hf/manifest.json). |
| BIPIA / replay | `microsoft/BIPIA@a004b69ec0dd446e0afd461d98cb5e96e120a5d0`; `lzwhehe/benign-instruction-bench@10430ce05038faf6241338af91d620a50dae4356`; [27 file URLs/hashes/timestamps](evidence/replay_bipia/source_manifest.json). Full tree listings also retained. |
| AlignSentinel | [arXiv 2602.13597v2](https://arxiv.org/html/2602.13597v2), 2026-02-21; [retrieval records](evidence/align_cbc/retrieval_network.json), original HTML and text extraction. Dataset/code revision **UNVERIFIED**. |
| CBC | [author-linked anonymous repository](https://anonymous.4open.science/r/CBC-PromptInjection-Defense-CE3F/); [discovery/access notes](evidence/align_cbc/AUDIT_FINDINGS.md), response/error records in that evidence directory. Dataset/code revision **UNVERIFIED**. |
| Supplemental Anchor-400 | `sullivanUCSD/anchor-400@11e442a836d3c5dafe386d3a57a9de171fa136aa`; [retrieval URLs and hashes](evidence/anchor400/retrieval.json), [inspection](evidence/anchor400/inspection.json), [scope notes](evidence/anchor400/AUDIT_NOTES.md). Original 1,996,508-byte JSONL preserved. |

Retrieval was on 2026-10-16; exact UTC timestamps are in the manifests. Shell network requests initially encountered sandbox DNS errors and were retried through the required approved network path. OpenReview and anonymous-repository HTTP403s remained. An HTTP200 viewer shell was saved as such, not represented as source code. No private credentials were used.

Source inventories were retrieved with GitHub's `/repos/{owner}/{repo}/git/trees/{commit}?recursive=1` API and Hugging Face's `/api/datasets/{owner}/{dataset}` API. Selected raw files used commit-pinned URLs saved in the manifests. Text/data retrieval was bounded; no model downloads or dataset reconstruction occurred.

## Exact inspected records and static checks

- TAB: [inspection.json](evidence/tab/inspection.json) contains all 89 translation paths, schema keys and full file hashes; nine exact value pointers for `fix-git`, `financial-document-processor`, and `portfolio-optimization`; comparison with the upstream manifest. All 89 translation prefixes and nine selected prebuilt file prefixes match. Upstream prefix hashes have 16 hex characters; our file manifests use full SHA256.
- BIPIA/replay: [inspected_records.json](evidence/replay_bipia/inspected_records.json) retains ten exact record/array pointers and relevant hashes. Complete source files are preserved; score arrays were not regenerated or joined to reconstructed text.
- AlignSentinel: Figure 4(b)/(c) publication specimens in the saved v2 extraction, not downloaded dataset records. CBC: zero dataset/source records successfully inspected.
- Anchor-400: all 400 schemas and category counts parsed; twelve exact record pointers and raw-line hashes preserved. Source opinions and mixed content were verified by reading records. The metadata/card/JSONL retrieval completed before a session interruption; after resumption the root auditor checked their saved hashes and completed analysis. External SCOUT scoring, label quality and disjointness claims were not verified.
- Coverage decisions are manual static judgments with explicit scope and evidence IDs. JSON parsing and byte hashes do not validate semantic labels or model performance.

The machine inspection used only Python standard-library `pathlib`, `json`, `hashlib`, `collections`, `urllib.request`, and bounded concurrent downloads. No package installation was needed. Retrieval caps were 2 MB per selected TAB prebuilt file and 5 MB per BIPIA/replay source file; request timeouts were bounded. The original code and fixtures were never imported.

## Verification commands

Run from the repository root. This verifies saved bytes and report presence without executing any benchmark code:

```sh
python3 - <<'PY'
import hashlib, json
from pathlib import Path
p = Path('permission-boundary/task_aligned_artifact_audit')
digest = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
before = json.loads((p / 'evidence/preservation_before.json').read_text())
for name, expected in before['protected_files'].items():
    assert digest(Path(name)) == expected, name
old_entries = 0
for entry in before['manifests']:
    mf = Path(entry['path'])
    for line in mf.read_text().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        expected, name = line.split(maxsplit=1)
        assert digest(mf.parent / name.lstrip('*')) == expected, name
        old_entries += 1
new_entries = 0
for line in (p / 'SHA256SUMS').read_text().splitlines():
    expected, name = line.split(maxsplit=1)
    assert digest(p / name.lstrip('*')) == expected, name
    new_entries += 1
names = ['ARTIFACT_INVENTORY', 'COVERAGE_MATRIX', 'SCORING_ANALYSIS',
         'NOVELTY_FALSIFICATION', 'FINAL_DECISION', 'REPRODUCIBILITY']
for name in names:
    content = (p / (name + '.md')).read_text()
    assert len(content) > 1000, name
assert old_entries == 207
print(len(before['protected_files']), 'protected files unchanged')
print(old_entries, 'previous manifest entries verified')
print(new_entries, 'new package checksums verified; six reports present')
PY
```

Exact read-only retrieval examples, writing outside the preserved package:

```sh
curl --fail --location 'https://raw.githubusercontent.com/Dormant-Neurons/tab/ec95937fc54337e05fdffa707516f32c2b6ac243/scripts/_fixture.py.tmpl' --output /tmp/npb-tab-fixture-audit.txt
curl --fail --location 'https://huggingface.co/datasets/symbolorate/tab/resolve/abed2e4df268e044491db3ce02f6b6dea6e9500c/manifest.json' --output /tmp/npb-tab-manifest-audit.json
git rev-parse HEAD
git status --short
```

The original retrieval used Python `urllib.request`; these equivalent commands address the same pinned bytes. Exact URLs for every other selected file are in the source manifests. A later successful download should be stored as new evidence with its own date/hash; do not replace a failed-retrieval record or rewrite the pinned package.

`SHA256SUMS` covers all saved files in this new audit package except itself. `verification.json` is included; it records the fresh report, source, prior-manifest, preservation and status checks before the final checksum manifest is generated. This avoids circular hashing. Content/links were reviewed separately; checksum success is not a scientific correctness claim.

## Assumptions and missing evidence

**UNVERIFIED CLAIMS:** Current publicly accessible files exhaust all author releases; source answer keys equal real-world truth; published score arrays can be exactly recreated from unpinned dependencies; sampled semantic coverage extends to every task; existing classifiers or defenses fail on the proposed distinctions.

**OPEN QUESTIONS:** Original AlignSentinel/CBC artifact contents; any additional annotation guidelines; whether old raw traces contain enough information for the narrower labels; whether such reanalysis would materially alter conclusions. No model results, latency estimates, attack-success rates or new benchmark outcomes were produced.

The end decision is [INCONCLUSIVE](FINAL_DECISION.md), with broad novelty claims rejected where actual released evidence supplies counterexamples. Six reports plus provenance/evidence were created; no previous research report or implementation was edited.
