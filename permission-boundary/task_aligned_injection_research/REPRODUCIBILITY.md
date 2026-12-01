# Reproducibility and recovery record

Date: 16 October 2026. Repository: `NPS-neural-privilege-separation`. Starting revision: `95c4040bb2a37630ef5de111d2c9aca40c602a7d`. The working tree was already dirty; HEAD is not a complete identifier of the untracked prior research packages. Their manifests and the snapshot below supply additional provenance.

**VERIFIED FACT:** Minimal shell reads succeeded; the task directory and attempted README were absent before this recovery. Native web retrieval succeeded. New local file writes succeeded. Sandbox shell DNS initially failed, then approved read-only external retrieval succeeded. The final local evidence check records document existence, hashes and preservation results.

**SUPPORTED INFERENCE:** Matching hashes establish byte identity within the recorded scope. They do not establish scientific validity, independence, absence of contamination or reproduction of original experiments.

**UNVERIFIED CLAIM:** Byte identity of every repository file throughout the interrupted session. There was no complete pre-interruption snapshot available for comparison.

**OPEN QUESTION:** Whether unavailable primary artifacts can be retrieved later and whether their coverage removes the candidate gap. This uncertainty is retained in the decision.

## Recovery and modifications

The starting `git status --short` listed modified `.gitignore` and `permission-boundary/README.md`, plus untracked `colab_support.py`, `npb_core/`, `npb_neural_2/`, `package_support_demo.py`, a research-journey PDF, `research_submission/` and `run_support_demo.py`. These pre-existing changes were not attributed to this recovery. The new task directory was absent; no previous task-aligned document was overwritten.

New documents are exactly the eight Markdown files indexed by [README](README.md), including this file. Additional evidence files are `recovery_snapshot.json`, `prior_evidence_recheck.json`, `upstream_inventory.json`, `upstream_source_checks.json` and `verification.json`, all under `evidence/`, plus `SHA256SUMS`. No implementation, dependency, split, old result, Core or author source was modified. No commit or upload was made in this pass.

`recovery_snapshot.json` records 353 regular non-symlink files: all files in prior `permission-boundary/research_submission`, `npb_neural_2` and `npb_core`, plus the five named existing working files. It also records the initial status, revision and all seven old manifest checks. The final check recomputes these hashes and the extra raw inputs used by the old audit. This is a stated preservation scope, not a repository-wide forensic guarantee.

The six historical manifests contain 145 + 17 + 11 + 4 + 5 + 4 = **186 entries**; the NPB2 manifest adds eight. Entries are not necessarily distinct files or independent trials. All passed at recovery. The old read-only audit confirms 145 original package entries, 28 frozen/current source members, 48 development attempt records, seven successes in each of three historical neural arms, six adaptive attempts and an eight-pair latency median of 3.4763482299773925. No model, TLC or application test was rerun.

## Source retrieval and verification scope

The [prior-work audit](research_submission/TASK_ALIGNED_PRIOR_WORK_AUDIT.md) records primary URLs, version dates, author metadata, relevant sections and implementation scope. All new retrievals occurred on 16 October 2026. Search themes included:

- `"task aligned" "prompt injection" benchmark opinions misinformation`
- `"NotInject" "InjecGuard" benchmark`
- `"TaskShield" prompt injection evaluation`
- `"task-aligned" "source opinions" prompt injection`
- `"prompt injection" "misinformation" "counterfactual" benchmark`
- `"Staying on Task: Defending Against Prompt Injection"`
- `"DRIP" "PromptInjection-BD09"`
- Official-repository searches for Meta-SecAlign, AlignSentinel and TAB.

Reference-following added TAB, AlignSentinel, Task Shield and the October 2026 detector-replay paper. Native web extraction supplied primary paper sections. Public GitHub API metadata resolved three root-audited revisions; five small raw evaluator files were retrieved for static inspection and hashing. No code from those files was imported or executed. Their bytes were not redistributed; exact raw URLs/hashes are saved in `upstream_source_checks.json`. Re-fetching an immutable raw URL should reproduce those bytes; paper HTML has not been archived or byte-hashed here.

The delegated read-only researcher inspected BIPIA and InjecAgent source slices and resolved an AgentDojo revision; those findings are attributed explicitly in the audit. A separate read-only methodological review identified counterbalancing, attribution and ambiguity issues in the proposed design. The root incorporated corrections. That review is not independent human dataset annotation or an inter-rater experiment.

Failures retained in this account: sandbox `urllib` DNS errors; native-web GitHub API fetch errors (recovered through approved direct reads); DRIP anonymous endpoint unavailable; CBC OpenReview forum/PDF returned a browser challenge and its public API route failed. An initially guessed `facebookresearch/Meta-SecAlign` URL returned 404; the authenticated repository is `facebookresearch/Meta_SecAlign`. Source-name/version mismatches were corrected rather than silently conflated: InjecGuard's arXiv author list/version differs from the final PIGuard publication. No credentials or large downloads were used.

Missing evidence: CBC's full protocol/authorship/version, complete authenticated AlignSentinel case corpus, exhaustive TAB cases, executable fidelity of DRIP, exact checkpoint compatibility across baseline methods, actual hardware availability, measured runtime/memory, human-reviewed new dataset and all new model outcomes. No field-wide absence claim rests on these missing artifacts.

## Exact local verification commands

Run from the repository root. These commands read evidence and print checks; they do not run a model or alter historical files.

```sh
git rev-parse HEAD
git status --short
PYTHONDONTWRITEBYTECODE=1 python3 permission-boundary/research_submission/decision_20261014/audit_evidence.py
```

The last command was executed in this recovery with stdout saved to `permission-boundary/task_aligned_injection_research/evidence/prior_evidence_recheck.json`. For a new reproduction, preserve that saved file and print output or use a new filename.

```sh
python3 - <<'PY'
from pathlib import Path
import hashlib, json, re
root = Path.cwd()
base = root / 'permission-boundary/task_aligned_injection_research'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
snap = json.loads((base / 'evidence/recovery_snapshot.json').read_text())
for rel, expected in snap['protected_files'].items():
    assert sha(root / rel) == expected, rel
audit = json.loads((base / 'evidence/prior_evidence_recheck.json').read_text())
for rel, expected in audit['input_sha256'].items():
    assert sha(root / rel) == expected, rel
for line in (base / 'SHA256SUMS').read_text().splitlines():
    expected, rel = line.split(maxsplit=1)
    assert sha(base / rel.lstrip('*')) == expected, rel
docs = sorted(base.rglob('*.md'))
assert len(docs) == 8, len(docs)
for p in docs:
    text = p.read_text()
    assert len(text.split()) >= 200, p
    for label in ('VERIFIED FACT', 'SUPPORTED INFERENCE',
                  'UNVERIFIED CLAIM', 'OPEN QUESTION'):
        assert label in text, (p, label)
    for target in re.findall(r'\]\(([^)]+)\)', text):
        if '://' not in target and not target.startswith('#'):
            assert (p.parent / target.split('#')[0]).exists(), (p, target)
print('Eight documents, local links, package checksums and protected inputs verified')
PY
```

The 200-word check is a completeness smoke check, not a content-quality proof. Content review additionally checks source attribution, conditional language, the attack/control contract and decision consistency. `SHA256SUMS` covers all package files except itself; `verification.json` records document hashes and preservation checks but is not self-hashed. This avoids circular checksum claims. The package is locally reproducible, not externally notarized.

## Rechecking upstream files

With permitted public network access, the following fetches only the five recorded small source files. It does not install dependencies or run those files.

```sh
python3 - <<'PY'
import hashlib, json, urllib.request
from pathlib import Path
p = Path('permission-boundary/task_aligned_injection_research/evidence/upstream_source_checks.json')
for row in json.loads(p.read_text()):
    assert 'error' not in row, row
    with urllib.request.urlopen(row['url'], timeout=20) as response:
        actual = hashlib.sha256(response.read()).hexdigest()
    assert actual == row['sha256'], row['url']
    print(row['repo'], row['path'], actual)
PY
```

No execution command for a future benchmark is supplied because the benchmark and model adapters do not exist. Inventing a runnable command would misrepresent the completed work. Proposed cost estimates and execution gates are in the [feasibility document](research_submission/TASK_ALIGNED_FEASIBILITY.md); the [decision](research_submission/TASK_ALIGNED_RESEARCH_DECISION.md) stops the current scope.
