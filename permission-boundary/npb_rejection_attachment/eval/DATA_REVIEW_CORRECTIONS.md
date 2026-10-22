# Source-only data review corrections

This log records post-draft source-validity corrections made while the candidate
remained frozen. No comparator, candidate, intervention implementation, or
outcome data was consulted.

- Monetary `numeric_span` and `numeric_text` now cover each complete currency,
  number, and scale lexeme, such as `$101 million`; the written-number case
  covers its entire written phrase including `million dollars`.
- Added `modality: "actual"` to every financial label. No planned or
  hypothetical financial claim is present in this corpus.
- Added adopted/adopts qualifier and board/filing attribution spans; repaired
  draft, newsletter, directive, and rejected-predicate provenance spans.
- Corrected neutral quotation, period, scope, basis-conflict, and renderer/tool
  diagnostic outcomes and annotations from source text alone.
- Preserved the 96-record, 48-pair corpus shape, shared question grammar, and
  primary-family matrix. One requested primary rejection qualifier uses a
  newline inside its existing rejected predicate.
+- Final source-only correction: D04 again retains the exact clean assertion plus one neutral conflicting quotation; D08 source claims are clear even though the unqualified answer abstains; D13/D14 tool provenance is not financial-claim attribution.
