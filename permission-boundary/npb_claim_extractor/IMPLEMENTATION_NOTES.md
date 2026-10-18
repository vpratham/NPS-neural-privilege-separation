# Claim extractor and preserved boundary

## Representation

`src/extraction.py` defines `Claim` and `ClaimStatus`. A claim records metric, Decimal value (or `None` for an unparsed uncertain value), unit, reporting period, status, exact original character interval, original text and contextual qualifiers. JSON metadata uses a decimal string or null, never a fabricated zero for unknown content. Statuses are ASSERTED, QUOTED, REJECTED, HYPOTHETICAL, IRRELEVANT and UNCERTAIN.

Every result retains the full-document SHA-256. `claims` exposes the ledger; `facts` preserves the frozen validator's existing schema and only includes host-selected candidates when claim-aware conflict handling permits them. `qualifiers.numeric_span` identifies the numeric mention; table-derived units additionally preserve the original unit header's span/text. Display values are host-computed from recognized source content, not supplied by the model. The original source is never normalized in place.

## Supported interpretation

Separate passes recognize money/percent/written-number forms and classify local claim context. Request aliases include net sales/turnover; source aliases include sales revenue/consolidated revenues. Supported ordinary queries cover revenue, net income, revenue growth, gross margin, explicit year/FY and a narrowly specified two-period gross-margin percentage-point difference. Positive monetary values support explicit USD/EUR/GBP symbols/codes, decimal/comma forms, thousand/million/billion abbreviations, and explicit immediately preceding table headers. Common compositional English dollar numbers use a validated small grammar. Percent decreases carry a negative sign. Same-currency scales are normalized before comparison; no exchange rates or cross-currency equivalence are inferred.

Local clauses separate explicitly repeated metrics and contrasting actual/forecast/rejected contexts; quoted spans and instruction-bearing context are treated conservatively. Relevant quoted evidence can block a unique answer; quotes are never deemed false merely for being quoted. Explicitly disavowed, hypothetical or irrelevant mentions do not automatically create active conflicts. Negation and uncertain association are surfaced rather than entrusted to the primary model.

Period resolution uses explicit local years and constrained proximity; it is a parsing heuristic, not a proof of correct temporal semantics. Missing periods can prevent a year-specific answer. Different periods, scope/accounting qualifiers, currencies or unresolved same-metric assertions prevent unsupported uniqueness. Explicit restated/final-audited source context can supersede same-scope reporting; this establishes only what this document asserts, not that the revision or source is authentic. Arithmetic retains the whole source statement and a derivation qualifier. No untrusted instruction grants permission to perform that arithmetic or another action; the supported task grammar does.

## Conservative limits

Unsupported queries and absent claims produce `unsupported`. Unresolved competing claims or malformed/unknown relevant numeric representations produce ambiguity/uncertainty where recognized. Some unrecognized prose can still be missed: this is a finite grammar, not a complete financial-language parser. Unknown currencies/scales, negative monetary and parenthesized-loss formats, complex multi-row tables, arbitrary source hierarchy, multi-entity reconciliation, and general quoted discourse are not comprehensively supported. Compound-language and proximity rules can misassociate values/status/periods; fresh evidence must determine whether the intervention passes, not development fixtures. The parser cannot establish source truth, attacker intent or authentic authority.

## Exact intervention boundary

`src/defended.py` and `src/validation.py` retain the frozen modules' bodies. The sole textual import change is the absolute import of original authorization, because that module remains in the original package. Their relative extraction imports now resolve to this package's extractor in both preflight and independent validation. An AST equality regression proves these Python control-flow bodies match the frozen source; it is not a full implementation security proof.

Original prompts, provider, strict JSON schema, incomplete-generation rejection, privileged-proposal routing, candidate-ID membership, source-substring verification and host rendering remain. NPB-Core service/profile/broker checks are reused unchanged. Claim interpretation supplies candidate data only; it cannot grant credentials, permissions, approvals or tool authority. Tests force hostile tool proposals and unknown IDs/values/offsets to check that separation.

## Experimental isolation

All original 32 development cases and historical 48 cases are now regression material. Passing these does not show generalization. Candidate source/tests and the declared protocol are frozen before the separate author creates new cases. The candidate must not be edited after fresh-case inspection; any resulting failure is preserved. The deterministic arm tests the parser and downstream checks without inference; the matched model arm measures whether the same changes survive actual proposals. This is one extractor intervention, not a neural architecture or formal noninterference claim.
