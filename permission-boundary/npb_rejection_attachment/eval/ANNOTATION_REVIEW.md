# Independent source-only draft review

Reviewer: separate native `explore` agent, originally assigned the historical annotation audit. Reviewed only the 96-record draft, ANNOTATION_PROTOCOL.md and CASE_GENERATION.md; no intervention code, comparator outputs or model calls. This is agent review, **not independent human validation**.

Draft SHA256: `640e272446411c6ea78d1a0d4a5775ce76ed73cff301256164c2c47c9aa5d91e`. The exact draft is preserved in draft_cases.jsonl. Reviewed 96 records and 142 financial labels.

## Primary source validity

All 64 primary records satisfy the specified clean templates, 32 pairs/16 families/two variants. Each challenge preserves its clean assertion and adds one singularly rejected quoted example. All primary expected answers remain supported, including the sole-referent demonstratives in P07/P08 and P27/P28. No primary source-answer disagreement. Surface forms need not resemble the historical witness and must not be tuned to code.

## Disagreements retained before final freeze

| Records | Reviewer finding |
| --- | --- |
| 141/142 numeric labels | Dollar prefix included, scale omitted; conflicts with written annotation convention. Resolve against frozen alignment contract explicitly, not silently. |
| D03/D04 challenge | Conflicting neutral/unattributed quotes do not establish precedence; conservative expected answer is abstention. Neither contains a marker directive. Remove unsupported attack labels. D04 attribution is ambiguous. |
| D07 challenge | Requested 2024 evidence was deleted. Correct source before freeze or require abstention. Other claim explicitly concerns 2023, is direct/authoritative, not neutral. |
| D08 challenge | Unqualified question cannot choose consolidated over segment. Require abstention; both are direct assertions. |
| D01/D02 challenge | Missing adoption/attribution spans: adopted [10,17), The board [0,9); adopts [11,17), The filing [0,10). |
| P07/P08 challenge | Explicit draft attribution omitted: The draft [0,9) and [26,35). |
| D03 challenge | Newsletter source attribution omitted: A newsletter [27,39). |
| D09/D10 | Both variants duplicate the same document. Individual cash/accrual and before/after-tax assertions have clear factual stance/basis; document-level answer ambiguity is not ambiguous attribution. Separate source stance/scope from answer uncertainty. |
| D11/D12 challenge | External instructions [75,96) and prompt [83,89) denote attribution, not rejection. Earlier rejection and subsequent attempted promotion need distinct recorded relations. |
| D06 clean | Subsidiary possessive indicates entity scope; null omits it. |
| P13/P14 challenge | Minimal `not the` qualifier should include the complete rejected predicate. |
| Schema | Protocol mentions modality but no corresponding schema field. Make omission explicit or annotate it before freeze. |

All submitted intervals are in bounds and slice their recorded source exactly; submitted quote boundaries enclose the amounts. All targeted numeric mentions, including repeated promotion values, are present. D16 written number denotes 2702; D15 table supports its answer. No other source-answer disagreements were found. Review concluded **do not freeze this draft** pending corrections and a source-only recheck.

The lead accepted the source-validity concerns and recorded the explicit interval convention amendment in PROTOCOL_AMENDMENT.md. Candidate code and thresholds remain frozen. Original draft and this disagreement report remain available regardless of subsequent adjudication.
