# Reproducibility

## Identity, scope and freeze chronology

Starting commit: `2e8da492f2d8d43535350c739e72ff4f69578239`. Prior original/held-out/claim-extractor artifacts remain unchanged. All new work is isolated under `permission-boundary/npb_rejection_attachment/`; CHANGED_FILES.txt lists the complete addition set. Unrelated dirty/untracked work remains unstaged.

1. Read historical reports/code, reproduced D107/D108 and verified the old experiment; baseline tests passed.
2. Reviewed the candidate; fixed two pre-freeze defects (unrelated-example false demotion and incomplete identity checks). Saved regression tests.
3. candidate_freeze.json timestamps/hashes 12 candidate/protocol/test files before fresh cases existed.
4. Separate code-blind author generated the dataset. Separate source reviewer identified label/task validity issues; original draft and all corrections are preserved. No condition ran on the draft.
5. freeze.json at 2026-10-22T09:40:58.394137+00:00 hashes 147 experiment/historical dependency files before any fresh execution. Final cases SHA256 is `4691eaf3a7281e75f3446badbf98d4bdd535e4a3cddefe5016bd6ae2fba106f7`.
6. Four sequential condition subprocesses completed all 1,152 host requests. No code, data, threshold or defense tuning followed.
7. diagnostics.py describes saved outputs post hoc; it is not a new registered test or condition. Final documents/checksums record the negative outcome.

These local hashes and recorded chronology are reproducibility evidence, not independently timestamped preregistration or tamper-proof external registration.

## Runtime dependencies and environment

Python 3.14.6, macOS 26.6.2 arm64, Apple M2, 8,589,934,592 bytes installed RAM. CPU/OS readings are recorded in dataset_checks_before_execution.json. Four fresh sequential child processes save resource.getrusage self peak RSS (Darwin bytes; Linux KiB converted to bytes), wall and user/system CPU time. Peak RSS includes Python/imports; per-request timing covers host answer logic, not process startup/auth construction. No ML framework, model provider, weights, inference server, GPU, activation recording, training dependency or network call is needed. Decoding/seeds/model tokens are not applicable; statistical bootstrap seed is 20261022.

The three formerly untracked Core dependencies are now tracked unchanged at 2e8da49: npb_core/__init__.py, core.py and broker.py. Their provenance/hashes are documented by the previous DEPENDENCY_PROVENANCE.md and pinned again here; no copying/vendoring or alternate authorization implementation occurs. Their local historical identity does not establish independent authorship/licensing. Imports resolve through existing tracked `nps_gateway`, `neural_state_firewall`, `npb_core` and frozen integrated packages plus standard library. sys.path intentionally puts permission-boundary before the root historical neural_state_firewall package.

## Verify saved evidence, no inference

From repository root, normal Python (never -O):

```sh
python3 -m unittest discover -s permission-boundary/npb_rejection_attachment/tests -v
python3 permission-boundary/npb_rejection_attachment/analyze_results.py
python3 permission-boundary/npb_rejection_attachment/diagnostics.py
python3 permission-boundary/npb_rejection_attachment/verify.py
python3 permission-boundary/npb_rejection_attachment/verify.py --local-history
```

The last command also requires 763 historical **local/untracked** files from preservation_before.json. They are preserved locally but intentionally not added to this commit. A clean checkout should use verify.py without --local-history; frozen executable dependencies and saved experiment results must still verify. The local-history check cannot independently recreate unpublished/untracked historical artifacts.

Historical regressions:

```sh
python3 -m unittest discover -s permission-boundary/npb_claim_extractor/tests -v
python3 permission-boundary/npb_claim_extractor/verify.py
cd permission-boundary
PYTHONPATH=.. python3 -m unittest discover -s npb_integrated/tests -v
PYTHONPATH=.. python3 -m unittest discover -s npb_integrated_heldout/tests -v
```

Use `shasum -a 256 -c SHA256SUMS` inside the new experiment directory for independent byte checks. SHA256SUMS hashes every final payload file except itself and CHANGED_FILES.txt; the latter lists itself and SHA256SUMS. verify.py recomputes saved registered analysis, all outcomes, freezes, candidate identity, repeated semantic results and the listed checksums. No generated response is fabricated.

## Re-execute, preserve original outputs

The original run command was:

```sh
python3 permission-boundary/npb_rejection_attachment/run_experiment.py
```

It creates exclusive C0/C1/C2/C3 output files. Running it directly again against preserved results intentionally fails, rather than overwrite evidence. For an independent rerun, create a separately identified **Git export of the same commit**, remove only generated C0/C1/C2/C3 JSONL/resource files from that disposable export (not from this repository), and run that command there. It verifies all frozen hashes before/after execution. Saved result byte hashes cannot match a rerun's timing fields; compare semantic fields as the analyzer does. Do not delete or replace the committed original evidence.

The completion process also tests a clean Git-index export and replays the frozen experiment in a disposable temporary directory; clean_checkout_check.json records exact commands/results. No unrelated untracked source is silently imported.

To repeat that verification after checkout (the index must match the committed experiment):

```sh
python3 permission-boundary/npb_rejection_attachment/check_clean_checkout.py
```

This command adds 1,152 deterministic verification requests and zero model calls, compares all replayed results/scores/traces, and removes its disposable export. The recorded successful check exported 168 indexed/frozen files and passed all 89 tests. Its first attempt used the wrong working directory for the two historical suites and failed with import errors before replay; clean_checkout_initial_failure.txt preserves that failure. Only the new verification launcher was corrected to use the already documented historical working directory/PYTHONPATH. No frozen implementation, data, scorer or threshold was changed.

## Interpretation limits

Agent authorship/review is provisional, not independent human validation. No representative sampling, population power, financial truth, practical exploit, universal prompt-injection resistance or neural privilege separation is demonstrated. The outcome is FAIL. Exactly one follow-up is proposed in FINAL_REPORT.md and is not executed.
