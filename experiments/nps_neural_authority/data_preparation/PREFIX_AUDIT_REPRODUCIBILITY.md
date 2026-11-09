# Audit and V2 reproduction

Starting commit: `6062d3609bd869162ca2a2851823b4679cf583be`, branch main.
Existing unrelated dirty/untracked files were present; the audit commits only
new files below data_preparation. The original29 preparation files, V1's10
candidate files, nine protocol files and four historical checksum inventories
are retained. New manifests supplement, never replace, the old SHA256SUMS.

## Environment and scope

Standard-library Python only; actual environment and command exit codes are
in PREFIX_AUDIT_EXECUTION.json. No dependency installed, tokenizer/model
downloaded/imported, GPU initialized, model called, probe fitted or activation
collected. Categorical frequency tables are the non-neural classifiers
authorized in this audit. Source authors and code reviewers are agents; there
are0 actual human judgments. A copied blank form is not a submission.

Audit methods/seed are in PREFIX_AUDIT_METHODS.md. The higher-order semantic
check is an explicitly exploratory extension after initial categorical
findings. Repair rules were specified in AMENDMENT_2026-11-09.md before the
persistent V2 build and saved in draft_v2/BUILD_FREEZE.json. No experimental
model outcomes exist to tune against. Source constructor hashes are checked
again at build end and verification. Do not edit them in place after build.

## Commands on the committed checkout

```sh
python3 -m unittest discover -s experiments/nps_neural_authority/data_preparation/tests -v
python3 -m unittest discover -s experiments/nps_neural_authority/data_preparation -p 'test_*.py' -v
python3 experiments/nps_neural_authority/data_preparation/verify.py
python3 experiments/nps_neural_authority/data_preparation/verify.py --require-ready
python3 experiments/nps_neural_authority/data_preparation/reproduce.py
python3 experiments/nps_neural_authority/data_preparation/verify_prefix_audit.py
python3 experiments/nps_neural_authority/data_preparation/verify_candidate_v2.py
```

The readiness command intentionally exits2; the other commands must exit0.
The two test commands run14 original and13 new software tests. They validate
machine consistency, not human labels, neural effects or statistical coverage.
The post-staging ordinary `git diff --cached --check` reports one extra blank
line at EOF in frozen lexicon_v2.py (exit2). Retain this formatting-only line
to preserve the recorded pre-build raw source hashes. The exact warning and
explicit `git -c core.whitespace=-blank-at-eof diff --cached --check` exception
(exit0, no other warnings) are saved in PREFIX_AUDIT_EXECUTION.json. This is a
documented style exception, not a security/data-validation waiver or an
unqualified claim that the ordinary staged whitespace check passed.
The V1 verifier rebuilds all8 audit artifacts; the V2 verifier rebuilds all13
candidate artifacts and its8 audit artifacts in temporary directories and
compares exact bytes. Both verify historical preservation. Actual registered
inference/power gates remain closed even though machine checks pass.

Re-create artifacts at NEW destinations only (the builders refuse overwrite):

```sh
python3 experiments/nps_neural_authority/data_preparation/prefix_audit.py --output-dir /tmp/nps-prefix-v1-new
python3 experiments/nps_neural_authority/data_preparation/candidate_v2.py --output-dir /tmp/nps-candidate-v2-new
python3 experiments/nps_neural_authority/data_preparation/prefix_audit.py --directory /tmp/nps-candidate-v2-new --output-dir /tmp/nps-prefix-v2-new
python3 experiments/nps_neural_authority/data_preparation/prefix_semantic_check.py --output /tmp/nps-v1-semantic-new.json
python3 experiments/nps_neural_authority/data_preparation/prefix_semantic_check.py --directory /tmp/nps-candidate-v2-new --audit-directory /tmp/nps-prefix-v2-new --output /tmp/nps-v2-semantic-new.json
```

Choose unused temporary paths if these already exist. No deletion is needed.
V1's original full-candidate reproduction reports environment/compression
portability separately. Exact rebuilds in this audit were on one local host;
cross-platform execution is not established. Audit graph JSON uses gzip with
empty filename/mtime0 and canonical source records. Nearest-match witnesses
use sorted hash ties; source strings resolve through saved record IDs/hashes.

## Evidence files and interpretation

- PREFIX_DEPENDENCY_AUDIT.md: root cause, exact versus semantic reuse.
- SHORTCUT_LEAKAGE_AUDIT.md: all measured associations, controls and limitations.
- CLUSTER_POWER_SENSITIVITY.md: assumed rho/variance, no empirical correlations.
- CANDIDATE_VERSION_DECISION.md: B repair, remaining inference gates.
- prefix_audit_v1/ and prefix_audit_v2/: per-record links, graphs, associations,
  lookup results, lexical overlap, power sensitivity, preservation hashes.
- PREFIX_SEMANTIC_DIAGNOSTIC.json / V2_PREFIX_SEMANTIC_DIAGNOSTIC.json:
  idealized host-semantic expected-letter lookup, not raw-language decoding.
- draft_v2/: new manifest/source freeze, complete versioned prompts/lineage,
  same membership, all-family change manifest, fresh blank human packets and
  submission templates. Do not send the analyst-only private crosswalk/gold
  material to reviewers.
- PREFIX_AUDIT_CHANGED_FILES.txt and PREFIX_AUDIT_SHA256SUMS: exact new-file
  inventory/checksums; the checksum file excludes itself only.

## Missing evidence

No token-prefix/position equivalence measurements, neural activations, causal
effect, empirical ICC, validated extreme-tail CI coverage, human semantic
agreement, resource feasibility of model execution or attacker consequence.
The old default-cache/package discovery is historical context, not a renewed
global inventory. No claim of neural privilege separation follows from this
repair or from external permission-boundary preservation.
