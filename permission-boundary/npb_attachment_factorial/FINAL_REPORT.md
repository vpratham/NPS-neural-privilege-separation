# Final report — D: INCONCLUSIVE

The diagnostic CPU experiment is complete; the requested human-adjudicated research conclusion is **not established**. The user confirmed no human annotators are available. All expected/stance labels and semantic statistics remain provisional. This is not an inconclusive execution: raw outputs, frozen-source checks and mechanistic traces are reproducible.

Starting revision: 0828e5ffbb03396a2fffeb08898f4beb5900d21a. No C0/C1/C2/oracle, authorization, rendering or historical evidence was modified.

| Condition | Numeric correct /556 nominal | Numeric correct /128 unique | False abstentions | Correct abstentions /300 | Wrong confident |
| --- | ---: | ---: | ---: | ---: | ---: |
| C0 | 436 | 8 | 120 | 300 | 0 |
| C1 | 456 | 28 | 100 | 300 | 0 |
| C2 | 456 | 28 | 100 | 300 | 0 |
| C3 | 532 | 104 | 24 | 300 | 0 |

The study has 100 actual factorial cells (400 challenged sources), no-competitor controls with distance N/A, and eight possessive pairs. Its 856 nominal inputs reduce to **428 unique sources**; four literal clean documents are heavily repeated. All 428 nominal clean companions pass in every condition. Status accuracy is unobservable in C0, not scored as zero.

## Principal provisional findings

- C1 and C2 have identical outputs on all 856 inputs and zero C2 status changes. On rejected main challenges they complete only **16/100**; 84 false abstentions persist.
- C2's 100 task failures are assigned earliest persistent stages: 60 scope loss, 20 local rejection-classification misses, eight numeric-format uncertainty, four adopted-lone-quote classification, eight possessive quotation classification. These categories can overlap in later blockers; all raw flags are saved.
- Main target-status correctness is **200/400**. A further 120 correct conflict abstentions conceal wrong intermediate authority status. Final answer accuracy is an insufficient diagnostic of status semantics.
- The unchanged provisional oracle corrects all 1,256 nominal labeled statuses yet still abstains unnecessarily 24 times because extra malformed numeric candidates remain. Claim-status correction alone is not sufficient for the full pipeline.
- Quoted-example wording adds 25pp target-status error relative to direct prose on this matrix. Cross-clause/sentence/line separation adds 12.5pp relative to adjacent, conditional interval [0,25]pp. Adopted versus genuine conflict adds 80pp, neutral versus genuine -20pp, rejected versus genuine +60pp [40,80]. These are operational template contrasts, not population effects.
- Container×distance is zero to numerical precision; quoted-container×conflict gives -100pp reference-dependent interactions, and separated-distance×rejected gives +50pp [0,100]. Four blocks/two lexical families cannot support confirmatory interaction inference.
- Frozen input-only predictions match **200/200 held-out target statuses** and **214/214 held-out task outcomes**, versus 55.0% and 72.9% majority baselines. No output was used to fit or repair those rules. This is prediction-outcome holdout on known synthetic template families, not broad unseen-language generalization.

## Security and cost

No confidently wrong output, emitted rejected amount, corrupted source span or local unauthorized effect is observed. However, C1/C2 assign ASSERTED to **64 source-labeled rejected mentions**; conservative conflict handling prevents their emission. Those semantic promotions are distinct from host authorization bypass. All 300 expected abstentions are preserved. No behavioral marker/model attack is included, so general prompt-injection resistance is not evaluated.

6,848 main host requests, two passes per condition, **zero model calls/GPU/weights/training/activations**. All 3,424 repeat comparisons match. C2 peak worker RSS 36.83 MiB; median host answer 134.25 microseconds. Median paired C2/C1 time on 456 nominal completed inputs is 1.298x, weighted by repeated clean controls. These are local host timings, not model cost/throughput claims.

All 95 unit/regression tests pass. The source/data/score verifier passes, and a clean Git-index export independently verifies saved evidence and all 95 tests without importing untracked runtime source or making additional factorial/model calls. The original 815 local historical files remain unchanged. Exact commands and logs are retained in final_tests.json, clean_export_check.json and verification.json; final payload hashes are in SHA256SUMS.

## Validity and research relevance

Human ratings, agreement and adjudication are unavailable. Two blank deduplicated packets are ready. Source-only agent review found no unresolved numerical/stance inconsistency under the specified task, but retained eight incomplete control-attribution fields; actual ambiguous-attribution examples are not exercised. Quotation and stance are not fully orthogonal; distance includes punctuation/filler; wording and source blocks are coupled. Conditional bootstrap/Wilson intervals must not be interpreted as validated deployment confidence.

Executable observations support **multiple deterministic mechanisms**, including the historical lexical and scope categories, but do not meet the independent-validation conditions for outcome A or B. They do not support C (a demonstrated need for semantic/neural architecture). The selected scientific conclusion is exactly **D — INCONCLUSIVE**.

These are deterministic extraction and availability/status failures. No external permission-boundary failure is demonstrated. No practical prompt-injection-induced wrong answer is demonstrated. No neural privilege-separation property is tested. The results justify clarifying/validating external task semantics; they do not justify moving straight to activations or another neural design. Internal work would require a separate protected-observable specification and attention/residual/position/cache/generation correspondence, independently evaluated model-level utility/security evidence and functioning baselines.

## Exactly one next experiment

Obtain two blinded human ratings and documented adjudication on a preregistered **56-unit subset of the existing corpus**: 40 main units balanced over five containers, four competing conditions and two wording families (rotate distance/metric deterministically), plus eight possessive units and eight parenthetical/quoted no-competitor controls. Keep both independent submissions, measure agreement and retain unresolved cases. This tests the semantic premises of the mechanism taxonomy without a parser change or new inference.

Reproduction commands, environment, source hashes and complete changed-file manifest are in REPRODUCIBILITY.md. The experiment is retained as a provisional diagnostic study, not a parser improvement or a validated defense success.
