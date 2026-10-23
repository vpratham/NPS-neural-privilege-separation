# Reproduce the frozen factorial audit

## Source and environment

Starting commit: `0828e5ffbb03396a2fffeb08898f4beb5900d21a`. New work is confined to this directory. C0/C1/C2/oracle and authorization/rendering are imported unchanged from tracked historical packages. No dependency is downloaded, copied or vendored. The previously repaired Core dependency gap remains repaired by the three files already tracked at 2e8da49. Git-index export verification checks the absence of hidden untracked runtime dependencies.

Python 3.14.6; macOS 26.6.2 arm64; eight logical CPUs. The preceding read-only hardware audit records Apple M2 and 8 GiB; this run does not pretend to have independently remeasured that hardware. Per-condition resource JSON records actual process high-water RSS in bytes (Darwin bytes; other platforms convert KiB), wall loop time, user/system CPU and 1,712 completed requests. Setup/hash/subprocess overhead is not included in every timing. No model/tokenizer/provider, decoding settings, GPU, activation recording or training is involved. Bootstrap seed is 20261022; human-packet shuffle seeds are 10601 and 10602.

## Chronology and artifact scope

procedure_freeze.json pins six design/generator/primary-predictor files before dataset creation. The source-only review and eight unavailable control-attribution fields are retained. The user confirmed no human annotators; two blank packets and private deduplication maps are preserved. PREREGISTRATION_ADDENDUM.md registers the separate numeric-format/task-error hypothesis after source generation but before any factorial outputs. No actual output was used to fit either predictor.

The pinned DESIGN.md retains its original DRAFT heading as immutable source; procedure_freeze.json records its procedural acceptance/freeze. No approval is inferred from a token or heading. Explicit user authorization governs this work. For C0, some machine counts sum an empty unavailable ledger to zero; `status_observable:false` is the eligibility mask, and these counts must be interpreted as UNAVAILABLE rather than measured zero semantic errors. Human-facing reports use that interpretation.

freeze.json pins 200 historical/runtime/experiment files before the 6,848-request run. All data and provisional labels are frozen. Case SHA256: `e638caeff81ae35700cbfc4d7025b9c34c8c798d9bb3275b52d6f27de98d9c61`. No system/scorer/data changes follow execution. describe.py is explicitly post-hoc description of saved outputs, not a new acceptance criterion or defense. Development errors and the pre-execution review's target-role integrity correction are recorded in DEVELOPMENT_LOG.md. The reviewer later hit a usage limit; root performed final checks rather than invent final independent approval.

## Verify saved evidence without new model/system responses

From repository root, use normal Python, never `-O`:

```sh
python3 -m unittest discover -s permission-boundary/npb_attachment_factorial/tests -v
python3 permission-boundary/npb_attachment_factorial/verify.py
python3 permission-boundary/npb_attachment_factorial/analyze.py
python3 permission-boundary/npb_attachment_factorial/describe.py
python3 permission-boundary/npb_attachment_factorial/verify.py --local-history
```

The last command additionally requires all 815 pre-existing local historical files in preservation_before.json, including intentionally untracked research. They are not added to this commit. A clean checkout uses verify.py without that flag. The default still verifies all frozen executable dependencies, dataset generation, blank packets, saved scores/traces, 3,424 repeat matches, factorial statistics, report existence and payload checksums. Statistical recomputation reads saved outputs; it does not run an assistant or model. SHA256SUMS covers all final payloads except itself and CHANGED_FILES.txt, avoiding recursive hashing. The changed-file manifest lists the full addition set including itself.

Clean indexed export, after the index matches the committed work:

```sh
python3 permission-boundary/npb_attachment_factorial/check_export.py
```

This copies only indexed/frozen blobs to a disposable directory, verifies saved evidence and runs all 95 tests without new factorial/model calls. It excludes the local-history check because unpublished historical files are not exported. clean_export_check.json records the result; original evidence remains untouched. No final-check result should be inferred if that file is absent or verification fails.

## Original generation/execution commands

Generation used the deterministic source-only command below **before execution freeze**. Its token is an accidental-generation guard, not a security authority or external approval mechanism.

```sh
python3 permission-boundary/npb_attachment_factorial/eval/generate.py --execute --freeze-token PARENT_APPROVED --output-dir permission-boundary/npb_attachment_factorial/eval/data
python3 permission-boundary/npb_attachment_factorial/execute.py
```

Both use exclusive creation to preserve existing data/results. Do not run them over original evidence. Re-execute only in a separately identified disposable Git export of the same commit: generate into a new output directory for byte comparison, or move only that export's result directory aside and run execute.py there. The runner checks source/data hashes before and after each sequential condition. New timings/resource timestamps differ; compare semantic result fields, scores and traces, not entire byte-identical runtime JSON. Both deterministic repeats are already saved. No condition has a model provider, and no expensive rerun is required to inspect any failure.

All 400 condition/cell rows and 51 matched factorial contrasts are in results/analysis.json. results/diagnostics.json joins every first-pass failed condition to its exact saved input/output and lists stage/secondary evidence. FAILURE_ANALYSIS.md provides an exact saved-case query. No LLM response or human judgment is fabricated. Human agreement/adjudication remain unavailable; final decision D is a validation limitation, not a hidden execution failure.

The final standard Git whitespace check reports one known cosmetic exception: an extra blank line at EOF in the procedure-frozen eval/DESIGN.md (line 168). Its original bytes are preserved to avoid rewriting the protocol after outcomes. git_diff_check_exception.json retains the failed check; excluding exactly that immutable file makes the remaining staged whitespace check pass. No other warning is accepted and no security/scientific criterion is changed. The repository is not described as having a completely clean whitespace check.
