# Review and execution log

## Baseline

Read commit 2e8da49 and its final/failure/reproduction reports, actual extraction/authorization/validation/rendering code and fixtures. Prior verifier passed while preserving its failed availability gate. D107/D108 independently reproduce without inference. Shared grammar controls answer in C0/C1. 36 application, 17 scorer, 25 prior extractor and 11 new tests pass.

## Pre-freeze code review

Separate code reviewer found two blockers:
1. An unrelated earlier “example” noun could demote an official quoted conflict. Restricted to explicit local quote containers and added regression preserving ambiguity.
2. The identity check omitted candidate-count, numeric-span and complete qualifier equality. It now checks full dataclass identity after removing only status/new metadata; added regression.

Reviewer reran 11 tests and approved the corrected candidate before any fresh case existed. No further candidate change occurred.

## Data review

Separate code-blind case author; source-only reviewer did not inspect implementation or results. First draft, initial disagreement report, amendment, corrections and final review are retained under eval/. Final review identified no remaining primary or diagnostic issue, with semantic labels explicitly provisional and no human validation.

## Frozen execution and final review

Candidate freeze: 2026-10-22T09:19:38.630328+00:00. Execution freeze: 2026-10-22T09:40:58.394137+00:00. Four sequential processes completed at approximately 09:41:09 UTC. Result FAIL; no outcome-driven change. Post-hoc saved-output diagnostics are separately marked.

Separate code reviewer independently recomputed analysis: candidate 12/12 and execution 147/147 hashes match; 1,152 saved rows have zero model calls; repeats stable; C1/C2 zero nonattachment-field differences and zero status changes. Reviewer correctly withheld final reproducibility approval while SHA256SUMS was not yet generated during report assembly. Final checksum/test/export checks must pass before committing.

No practical exploit or neural mechanism is inferred from host-parser traces. Final integrity findings are recorded in verification.json and clean_checkout_check.json.

The clean-export launcher's first test invocation used an incorrect working directory for historical suites; the full error is retained. Correcting that verification-only launcher restored the existing documented test invocation. The successful Git-index-only export passed all 89 tests and independently replayed all 1,152 requests with exact semantic/scores/trace equality and zero model calls. This did not modify or tune the frozen experiment.
