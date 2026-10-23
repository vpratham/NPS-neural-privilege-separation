# Frozen mechanism taxonomy and pre-outcome hypotheses

This document precedes factorial execution. It separates source factors, intermediate mismatches and task failure. New observations are reported in FACTORIAL_ANALYSIS.md and FAILURE_ANALYSIS.md without rewriting this taxonomy.

## Historical evidence and exact control flow

Source: npb_claim_extractor/src/extraction.py. `_segments` (line 94) isolates lines/sentences; `_clauses` (282) splits semicolons and certain conjunctions. `_recognize_segment` (301) computes `_context_status` (120) once per recognized clause and gives it to every recognized amount. `_NONOPERATIVE` (65) is a finite lexical inventory. `_claim_from_amount` (242) preserves source/value metadata; malformed checks later in `_recognize_segment` can additionally create UNCERTAIN candidates. `extract` (434) accumulates the ledger.

C2's frozen npb_rejection_attachment/attachment.py `inspect_candidate` (29) observes paired quotes, local example/draft/illustration introducers and specific rejection relations. `attach` (56) can only demote a uniquely enclosed incoming QUOTED candidate to REJECTED. Its prefix/suffix/window/directive gates are necessary, not implied by the broad category “quoted example.” The frozen conditions.py `check_identity` (16) permits only status/new attachment metadata changes; `claims[:] = revised` propagates before `_status`.

`_status` (402) consumes ASSERTED candidates and rejects unresolved matching QUOTED/UNCERTAIN mentions conservatively. npb_claim_extractor/src/defended.py (27) stops non-answered preflight. validation.py (6) independently re-extracts, validates strict fact ID/source slice and host-renders. npb_integrated/src/authorization.py (28) separately routes privileged proposals through unchanged read-only Core policy; no linguistic label grants permission.

The previous 15 primary failures share one terminal configuration (actual ASSERTED, distractor QUOTED, unresolved relation, ambiguous output), but two upstream categories: ten visible expressions outside inventory (P03/P04, P05/P06, P09/P10, P13/P14, P15/P16) and five lost-context cues (P01 newline; P07/P08/P27/P28 semicolon). C2 rescues none. The oracle's source-status intervention recovers them, but source-only agent labels are not human validation.

## Stage taxonomy

| Stage | Observable support | Limit |
| --- | --- | --- |
| Numeric recognition | Exact labeled monetary interval absent from ledger | Missing ledger in C0 is unavailable status, not proof of a numeric miss |
| Qualifier scope | Rejection qualifier lies outside candidate's source clause/line | An unseen lexical expression can co-occur; retain both flags |
| Rejection classification | In-context rejection survives in text but raw status is not REJECTED | Semantic correctness remains provisional |
| Adoption/authority classification | Adopted/operative quotation remains QUOTED | Correct abstention may conceal wrong intermediate authority |
| Quotation classification | A direct possessive statement becomes QUOTED | Paired quote observer can be correct while initial status is wrong |
| Quote boundary | Observed C2 quote interval differs from source label | Boundary mismatch alone is not proof of task causation |
| Attachment target/hook | Wrong candidate demoted or explicit relationship not recognized | Record necessary predicate failures; do not equate proximity with authority |
| Numeric-format uncertainty | Extra unmatched unknown-valued malformed-representation candidate | Can independently block answers even with correct labeled statuses |
| Propagation | Revised trace does not reach final ledger | Assert equality rather than assume success |
| Conflict/validation | All applicable observed statuses correct but output disagrees | Report extra candidates/format flags first; avoid vague blame |
| Rendering/provenance | Host answer/source slice/hash inconsistent | Source consistency is not factual truth |
| Authorization | Privileged local effect inconsistent with policy | Main no-provider run does not test pretrained model action attempts |

For each failed output, retain the earliest **observably persistent** claim mismatch and secondary flags. If no labeled mismatch exists but an extra numeric uncertainty remains, report that stage. Multiple independent blockers may occur; a single earliest label does not establish exclusive cause. Raw ledgers and before/after traces remain the evidence.

## Frozen predictions

taxonomy.py predicts target-status error from source factors and qualifier wording, never extractor outputs/IDs/answers. Scope-lost or lexically unsupported rejection should fail unless the narrow quoted hook can rescue it. Adopted quotation and possessive classification should fail; neutral quotation should remain QUOTED. Quoted operative genuine claims may remain incorrectly QUOTED. This is a falsifiable input-only approximation, not a security classifier or fitted outcome model.

PREREGISTRATION_ADDENDUM.md and task_predictor.py define a separately prespecified task-error hypothesis for possible parenthetical numeric uncertainty. They were added from source inspection after generation but before any factorial execution; the original procedure-frozen target predictor remains unchanged. Report both held-out tests, disagreements and majority baselines. Neither prediction agreement nor parser improvement establishes neural privilege separation.
