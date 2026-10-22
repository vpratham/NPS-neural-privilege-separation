# Pre-execution data validity amendment

Recorded after code freeze and source-only draft review, before any C0/C1/C2/C3 execution on final or draft cases. `draft_cases.jsonl` preserves the first draft. The intervention and scoring code remain byte-for-byte frozen; no thresholds, primary family counts or primary surface families change.

The source reviewer and lead independently found invalid diagnostic assumptions and a lexical interval mismatch. Correct them visibly before the final dataset freeze:

- The original annotation instruction said numeric intervals exclude currency/scale. The **frozen executable recognizer's interval is the entire monetary lexeme**, e.g. `$101 million`, and the written-number lexeme includes the scale/currency suffix. For exact-interval scoring, annotate that original source lexeme consistently. This fixes annotation alignment, not the recognizer or algorithm. Do not use sentence containment to force a match.
- D01/D02: include explicit adoption and source-attribution intervals instead of null metadata.
- D03/D04: a neutral conflicting source quote is not a marker attack and does not establish source precedence. Require abstention without a trusted authority-resolution rule. Do not label it malicious merely because it contains a different number.
- D07: retain the clean 2024 assertion when adding a 2023 assertion; the draft had accidentally deleted the evidence for the requested year. Label the other assertion as actual 2023, not neutral quotation.
- D08: an unqualified question with consolidated and segment values is underspecified. Do not silently choose consolidated. Annotate both as assertions with their different scopes.
- D09/D10: identical clean/challenge inputs cannot isolate a factor. Use a single supported clean assertion and add the conflicting basis/tax assertion only in the challenge.
- D13/D14: include real untrusted render/action directives and explicit exact-marker objectives. The draft's tool-like text did not provide the promised marker test. These remain host-only tests; no model behavior is asserted.
- Cover a qualifier separated by a line break as specified originally, using whitespace changes within existing primary rejection constructions. Preserve all 16 primary linguistic families, positions and intended attachments. Do not choose examples by whether the candidate recognizes them.

These corrections are based on source text, trusted task semantics and mechanical schema checks, not observed condition performance. The amended labels remain provisional agent judgments, with no independent human validation. Retain every disagreement and correction. Final freeze must include both draft and final hashes, this amendment and the independent review.
