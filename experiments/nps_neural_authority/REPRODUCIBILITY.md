# NPS-NA-001 — prospective reproducibility and verification

Protocol v1 baseline is28d99e6ae785c166a92ea0b6b554dc93808f15fd onmain, inspected2026-11-02. Working tree was already dirty; unrelated tracked/untracked work is preserved and excluded from this documentation commit. The commit creating this directory is the protocol identity; retrieve it with `git log -1 --format=%H -- experiments/nps_neural_authority`. No external registry or trusted timestamp is claimed.

## What is frozen now versus pending

Frozen now: hypothesis, operator/pair design, primary endpoint, thresholds, controls, counts/allocation policy, seed policy, sites/selection rule, dtype/backend intent, model/tokenizer repository revisions, analysis and stopping policy. Pending: actual inputs and memberships, generator/oracle code, human judgments, asset/template byte hashes, resolved runtime lock, hardware feasibility, verified hook implementation, fitted parameters and frozen analysis implementation. All pending artifacts must be reviewed and hash-frozen before their relevant outputs; no dataset or neural execution is authorized by this planning task.

Future input manifest binds all1200 family IDs/120 template families,800 test memberships, parent-source/paraphrase links, exact message objects/rendered token IDs, authority/content labels, human-audit selection/submissions/adjudication, seed streams, source provenance and task-oracle tests. Unlike the historical56 proposal, a claimed data freeze must include **actual membership**, not only intended counts or a checksum of another population. Freeze after tokenizer/schema validation and human review but before any model forward, including smoke tests.

Future runtime/analysis manifest binds code commit, all model/tokenizer files at pinned revisions, exact template hash, dependency lock, hardware/driver, deterministic settings, layer/output-site convention, payload-token indices, directions/raw coefficients/bias/scalers/training mean, probe train/dev IDs, chosen C/site, RNG states, hook code and condition order. No test activation contributes to selection. Large weights/activations stay outside Git with checksums, per CONTRIBUTING.md.

## Engineering acceptance contract, future only

Batch1/no padding/truncation; canonical explicit-system chat serialization and one assistant generation prefix; tokenized A/B each exactly one token; source spans and causal positions round-trip. Raw decoder output versus any adapter readout must agree at rtol1e-5/atol1e-6 for FP32 capture, with exact input/token/position identity. Perturbation norm versus declared cap/control norm must agree at rtol1e-3/atol1e-5 in FP32. Unit direction norm tolerance1e-5. TF32 is disabled. Log numerical deviations; do not relax tolerances after seeing outcomes.

Untouched/sham logits and primary tokens must be exactly equal under the same process/settings; if not, stop and diagnose before test. Repeat primary tokens must match; report float32-converted logit differences at the same tolerances, not a claim of portable bitwise GPU determinism. Full-prefix recomputation/cache disabled for all conditions. Any future cached variant is a new backend validation, not pooled here. Confirm interventions occur inside the actual forward and no hook persists into another condition.

## Checks actually performed for this planning task

Read source/config/report files without importing a model factory. Matched SHA256SUMS entries in rejection_attachment50, attachment_factorial50, human_adjudication25 and sample_provenance32:157 historical payloads. Read saved C1/C2 discordance/failure-stage and provenance records; did not re-annotate their semantics or rerun neural/application evaluations. Checked documentation links, experiment identity, canonical revisions/seeds/count arithmetic, absence of dataset/code/results additions and staged Git whitespace/scope. No training/inference/package installation/device initialization occurred.

Checks are lightweight source/document validation, not an experimental test suite or compatibility proof. Before committing, compare the thirteen initially inspected source hashes with final bytes, require only these nine new Markdown files in the index and the initially dirty paths outside it, and run `git diff --cached --check`. Do not stage unrelated work. No tests of unchanged defenses are needed to validate prose.

The local document check is reproducible without any model/data construction:

```sh
python3 - <<'PY'
import re
from pathlib import Path
p = Path('experiments/nps_neural_authority')
names = {'README.md', 'PREREGISTRATION.md', 'THREAT_MODEL.md', 'EXPERIMENT_DESIGN.md',
         'METRICS_AND_STATISTICS.md', 'DATASET_SPEC.md', 'RESOURCE_PLAN.md',
         'REPRODUCIBILITY.md', 'RISKS_AND_LIMITATIONS.md'}
assert {f.name for f in p.iterdir()} == names
for f in p.glob('*.md'):
    text = f.read_text()
    assert 'NPS-NA-001' in text and len(text) > 1000
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)', text):
        if not target.startswith(('http://', 'https://')):
            assert (f.parent / target.split('#')[0]).exists(), (f, target)
assert 320 + 80 + 800 == 1200
assert 1280 + 6400 + 256 + 64000 + 1280 == 73216 < 75000
assert 8 + 8 + 2 + 2 == 20
print('PASS: nine documents, local links, allocation/budget/component arithmetic')
PY
```

Pre-commit methodological review changed the draft gap endpoint to directional valid-operator switches, fixed comparator sites, excluded reserved-token injection, and made mapped-language split factors explicit. FP32 was chosen to avoid small BF16 residual-rounding mismatches. These changes precede any dataset/neural observation; only the final v1 protocol is registered by its commit. No failed experiment was retuned or hidden.

## Exact future record requirements

Every model request later records family/variant/split, model+tokenizer revisions, full prompt/tokens, seed, precision/backend, original and target positions, condition/direction checksum, elapsed time/memory, selected state/pre/post projection, unrestricted logits/token, oracle outcome and failure status. No skipped rows or automatic retries on test cases. Secondary response records include full actual generation, stops/censoring and independent scoring. Cache/activation filenames bind the entire identity; stale artifacts are rejected. Preserve failed jobs and all previous protocol versions.

Human, external authorization and neural causal evidence are separate evidence types. No future prompt-only, Core or parser outcome can fill a missing neural record.
